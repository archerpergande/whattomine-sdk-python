# Generated from tests/integration/_async/conftest.py. Do not edit directly.
from collections.abc import Iterator

import pytest

from unofficial_whattomine import WhatToMine


@pytest.fixture
def client(mock_url: str) -> Iterator[WhatToMine]:
    """Exercise the real HTTP backend using a dummy token."""
    with WhatToMine(api_token="test-only", base_url=mock_url, max_retries=1) as client:
        yield client
