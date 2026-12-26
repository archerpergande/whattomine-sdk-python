"""Live smoke tests for custom gpus."""

import pytest

from unofficial_whattomine import AsyncWhatToMine

from ..assertions import check_metadata

pytestmark = pytest.mark.asyncio(loop_scope="session")


@pytest.mark.tier("free", "GET /custom_gpus")
async def test_async_list_custom_gpus(client: AsyncWhatToMine) -> None:
    result = await client.custom_gpus.list()
    check_metadata(result)
    assert isinstance(result.data, list)
