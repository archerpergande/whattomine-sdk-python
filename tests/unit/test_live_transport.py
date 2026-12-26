"""Verify live-test safeguards with an in-memory transport."""

from pathlib import Path

import httpx2
import pytest

from tests.live.transport import LiveTransport

BASE = "https://whattomine.com/api/v1"


async def test_live_budget_counts_timeouts_and_normalizes_ids() -> None:
    attempts = []

    async def timeout(request: httpx2.Request) -> httpx2.Response:
        attempts.append(request)
        raise httpx2.ReadTimeout("offline")

    transport = LiveTransport(httpx2.MockTransport(timeout), {"GET /gpus/{id}/history"})
    async with httpx2.AsyncClient(transport=transport) as client:
        with pytest.raises(httpx2.ReadTimeout):
            await client.get(f"{BASE}/gpus/1/history")
        with pytest.raises(AssertionError, match="repeated"):
            await client.get(f"{BASE}/gpus/2/history?coin_tag=BTC")
        with pytest.raises(AssertionError, match="Unplanned"):
            await client.get(f"{BASE}/coins")
        with pytest.raises(AssertionError, match="destination"):
            await client.get("https://example.org/api/v1/gpus/1/history")
    assert len(attempts) == 1


@pytest.mark.parametrize(
    ("path", "status", "body", "capture"),
    [
        ("coins", 200, b'[{"reward":0.1234567890123456789}]', True),
        ("coins", 200, b'{"echo":"secret-token"}', False),
        ("coins", 200, b"not JSON", False),
        ("coins", 402, b'{"error":"account details"}', False),
        ("custom_asics", 200, b'[{"name":"private"}]', False),
        ("custom_gpus", 200, b'[{"name":"private"}]', False),
    ],
)
async def test_live_recording_filters_sensitive_data(
    tmp_path: Path, path: str, status: int, body: bytes, capture: bool
) -> None:
    def respond(request: httpx2.Request) -> httpx2.Response:
        return httpx2.Response(
            status, content=body, headers={"Set-Cookie": "private", "X-RateLimit-Used": "42"}
        )

    transport = LiveTransport(httpx2.MockTransport(respond), {f"GET /{path}"}, tmp_path)
    async with httpx2.AsyncClient(transport=transport) as client:
        response = await client.get(
            f"{BASE}/{path}?key=private", headers={"Authorization": "Token secret-token"}
        )
        assert response.content == body

    metadata = (tmp_path / f"get_{path}.json").read_text(encoding="utf-8")
    assert "X-RateLimit-Used" in metadata
    assert "private" not in metadata and "secret-token" not in metadata
    recording = tmp_path / f"get_{path}.body.json"
    if capture:
        assert recording.read_bytes() == body
    else:
        assert not recording.exists()
