# Generated from tests/unit/_async/conftest.py. Do not edit directly.
from collections.abc import Iterator

import httpx2
import pytest

from tests.unit.support import MockAPI
from unofficial_whattomine import WhatToMine


@pytest.fixture
def http(api: MockAPI) -> Iterator[httpx2.Client]:
    with httpx2.Client(transport=httpx2.MockTransport(api)) as http:
        yield http


@pytest.fixture
def client(http: httpx2.Client) -> Iterator[WhatToMine]:
    with WhatToMine(api_token="unit-token", http_client=http) as client:
        yield client


@pytest.fixture
def retry_client(http: httpx2.Client, monkeypatch: pytest.MonkeyPatch) -> Iterator[WhatToMine]:
    monkeypatch.setattr("unofficial_whattomine._common.retry.random.uniform", lambda *_: 0)
    with WhatToMine(api_token="secret", http_client=http, max_retries=2) as client:
        yield client
