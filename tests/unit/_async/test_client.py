import httpx2
import pytest

from tests.unit.support import MockAPI
from unofficial_whattomine import AsyncWhatToMine
from unofficial_whattomine.exceptions import ConfigurationError


async def test_async_borrowed_client(http: httpx2.AsyncClient, api: MockAPI) -> None:
    api.respond([])
    async with AsyncWhatToMine(
        api_token="secret", base_url="https://example.test/v2/", timeout=3, http_client=http
    ) as client:
        await client.coins.list()
    assert not http.is_closed
    assert "Authorization" not in http.headers
    (request,) = api.requests
    assert str(request.url) == "https://example.test/v2/coins"
    assert request.headers["Authorization"] == "Token secret"
    assert request.headers["Accept"] == "application/json"
    assert request.extensions["timeout"]["read"] == 3
    await client.aclose()
    with pytest.raises(ConfigurationError, match="closed"):
        await client.coins.list()
    assert len(api.requests) == 1


async def test_async_owned_client_closes_on_failure() -> None:
    client = AsyncWhatToMine(api_token="secret")
    with pytest.raises(RuntimeError, match="caller"):
        async with client:
            raise RuntimeError("caller")
    assert client._backend._http.is_closed
    await client.aclose()
    with pytest.raises(ConfigurationError, match="closed"):
        async with client:
            pytest.fail("closed SDK was reopened")


async def test_async_closed_transport(client: AsyncWhatToMine, http: httpx2.AsyncClient) -> None:
    await http.aclose()
    with pytest.raises(ConfigurationError, match="closed"):
        await client.coins.list()
