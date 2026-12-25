"""Check strict validation independently of the SDK's client-side rules."""

from contextlib import closing

import httpx2
import pytest

from tests.integration.mock import MockServer


def test_invalid_request(mock_url: str) -> None:
    with httpx2.Client(base_url=mock_url, trust_env=False) as http:
        assert http.get("/calculate", params={"fee": 101}).status_code == 400
        assert http.post("/calculate").status_code == 400


def test_invalid_registration(mock_server: MockServer) -> None:
    with pytest.raises(httpx2.HTTPStatusError) as exc:
        mock_server.register("GET", "/coins", status=599)
    assert exc.value.response.status_code == 400


def test_cleanup_is_isolated(mock_server: MockServer, mock_url: str) -> None:
    retained = mock_server.register("GET", "/coins", status=429)
    with closing(MockServer(mock_url)) as other:
        removed = other.register("GET", "/algorithms", status=429, count=2)
    with httpx2.Client(base_url=mock_url, trust_env=False) as http:
        assert http.get(f"/_mock/stubs/{retained}").status_code == 200
        assert http.get(f"/_mock/stubs/{removed}").status_code == 404
