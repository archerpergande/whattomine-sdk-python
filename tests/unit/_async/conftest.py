from collections.abc import AsyncIterator

import httpx2
import pytest

from tests.unit.support import MockAPI
from unofficial_whattomine import AsyncWhatToMine


@pytest.fixture
async def http(api: MockAPI) -> AsyncIterator[httpx2.AsyncClient]:
    async with httpx2.AsyncClient(transport=httpx2.MockTransport(api)) as http:
        yield http


@pytest.fixture
async def client(http: httpx2.AsyncClient) -> AsyncIterator[AsyncWhatToMine]:
    async with AsyncWhatToMine(api_token="unit-token", http_client=http) as client:
        yield client


@pytest.fixture
async def retry_client(
    http: httpx2.AsyncClient, monkeypatch: pytest.MonkeyPatch
) -> AsyncIterator[AsyncWhatToMine]:
    monkeypatch.setattr("unofficial_whattomine._common.retry.random.uniform", lambda *_: 0)
    async with AsyncWhatToMine(api_token="secret", http_client=http, max_retries=2) as client:
        yield client
