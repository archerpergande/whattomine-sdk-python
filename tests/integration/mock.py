"""Test-only client for the WhatToMine mock's control API."""

from contextlib import ExitStack
from typing import Literal, TypedDict

import httpx2


class StubMatch(TypedDict, total=False):
    """Request fields the mock must match before delivering a stub."""

    params: dict[str, str]
    query: dict[str, str]
    headers: dict[str, str]
    body: object


class MockServer:
    """Track registrations made by one test on an externally managed mock."""

    def __init__(self, base_url: str) -> None:
        self._cleanup = ExitStack()
        self._http = self._cleanup.enter_context(
            httpx2.Client(base_url=base_url, timeout=5, trust_env=False)
        )

    def health(self) -> bool:
        """Check the control endpoint and its expected JSON payload."""
        response = self._http.get("/_mock/health")
        return response.status_code == 200 and response.json() == {"status": "ok"}

    def register(
        self,
        method: Literal["GET", "POST"],
        path: str,
        *,
        status: int,
        headers: dict[str, str] | None = None,
        body: object | None = None,
        match: StubMatch | None = None,
        count: int = 1,
    ) -> str:
        """Register a finite-use response and arrange cleanup even on test failure."""
        response: dict[str, object] = {"status": status}
        if headers is not None:
            response["headers"] = headers
        if body is not None:
            response["body"] = body
        payload: dict[str, object] = {
            "method": method,
            "path": path,
            "count": count,
            "response": response,
        }
        if match is not None:
            payload["match"] = match
        result = self._http.post("/_mock/stubs", json=payload)
        result.raise_for_status()
        stub_id: str = result.json()["id"]
        self._cleanup.callback(self.remove, stub_id)
        return stub_id

    def remove(self, stub_id: str) -> None:
        """Delete a registration unless delivery already consumed its final use."""
        response = self._http.delete(f"/_mock/stubs/{stub_id}")
        if response.status_code != 404:
            response.raise_for_status()

    def close(self) -> None:
        """Release this test's stubs and close the control connection."""
        self._cleanup.close()
