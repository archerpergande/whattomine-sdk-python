"""Enforce the collected request budget before sending anything to WhatToMine."""

import json
import re
from datetime import UTC, datetime
from pathlib import Path

import httpx2


class LiveTransport(httpx2.AsyncBaseTransport):
    def __init__(
        self, inner: httpx2.AsyncBaseTransport, planned: set[str], directory: Path | None = None
    ) -> None:
        self.inner = inner
        self.planned = frozenset(planned)
        self.attempted: set[str] = set()
        self.directory = directory

    async def handle_async_request(self, request: httpx2.Request) -> httpx2.Response:
        url = request.url
        if (
            url.scheme != "https"
            or url.host != "whattomine.com"
            or url.port is not None
            or url.userinfo
            or not url.path.startswith("/api/v1/")
        ):
            raise AssertionError("Unexpected live API destination")
        path = re.sub(r"/[0-9]+/", "/{id}/", url.path.removeprefix("/api/v1"))
        operation = f"{request.method} {path}"
        if operation not in self.planned or operation in self.attempted:
            raise AssertionError(f"Unplanned or repeated live request: {operation}")
        # A timeout can still consume quota.
        self.attempted.add(operation)
        response = await self.inner.handle_async_request(request)
        if self.directory is not None:
            try:
                await response.aread()
                record(self.directory, operation, request, response)
            except BaseException:
                await response.aclose()
                raise
        return response

    async def aclose(self) -> None:
        await self.inner.aclose()


def record(
    directory: Path, operation: str, request: httpx2.Request, response: httpx2.Response
) -> None:
    """Capture public payloads before SDK validation, excluding private devices and errors."""
    headers = {}
    for name in ("X-RateLimit-Limit", "X-RateLimit-Used", "X-RateLimit-Remaining"):
        value = response.headers.get(name, "")
        if value.isascii() and value.isdecimal():
            headers[name] = value
    metadata = {
        "operation": operation,
        "received_at": datetime.now(UTC).isoformat(),
        "status_code": response.status_code,
        "headers": headers,
    }
    stem = operation.lower().replace(" /", "_").replace("/", "_").replace("{id}", "id")
    (directory / f"{stem}.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    if response.status_code != 200 or operation.startswith("GET /custom_"):
        return
    try:
        payload = json.loads(response.content)
    except ValueError:
        return
    token = request.headers.get("Authorization", "").removeprefix("Token ")
    if (
        isinstance(payload, (list, dict))
        and token
        and token.encode() not in response.content
        and token not in json.dumps(payload, ensure_ascii=False)
    ):
        # Keep the original decimal representations for later replay.
        (directory / f"{stem}.body.json").write_bytes(response.content)
