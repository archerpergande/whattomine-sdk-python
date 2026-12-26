# Generated from tests/unit/_async/test_client.py. Do not edit directly.
import httpx2
import pytest

from tests.unit.support import MockAPI
from unofficial_whattomine import WhatToMine
from unofficial_whattomine.exceptions import ConfigurationError


def test_borrowed_client(http: httpx2.Client, api: MockAPI) -> None:
    api.respond([])
    with WhatToMine(
        api_token="secret", base_url="https://example.test/v2/", timeout=3, http_client=http
    ) as client:
        client.coins.list()
    assert not http.is_closed
    assert "Authorization" not in http.headers
    (request,) = api.requests
    assert str(request.url) == "https://example.test/v2/coins"
    assert request.headers["Authorization"] == "Token secret"
    assert request.headers["Accept"] == "application/json"
    assert request.extensions["timeout"]["read"] == 3
    client.close()
    with pytest.raises(ConfigurationError, match="closed"):
        client.coins.list()
    assert len(api.requests) == 1


def test_owned_client_closes_on_failure() -> None:
    client = WhatToMine(api_token="secret")
    with pytest.raises(RuntimeError, match="caller"), client:
        raise RuntimeError("caller")
    assert client._backend._http.is_closed
    client.close()
    with pytest.raises(ConfigurationError, match="closed"), client:
        pytest.fail("closed SDK was reopened")


def test_closed_transport(client: WhatToMine, http: httpx2.Client) -> None:
    http.close()
    with pytest.raises(ConfigurationError, match="closed"):
        client.coins.list()
