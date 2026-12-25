from collections.abc import AsyncIterator

import pytest

from unofficial_whattomine import AsyncWhatToMine


@pytest.fixture
async def client(mock_url: str) -> AsyncIterator[AsyncWhatToMine]:
    """Exercise the real HTTP backend using a dummy token."""
    async with AsyncWhatToMine(api_token="test-only", base_url=mock_url, max_retries=1) as client:
        yield client
