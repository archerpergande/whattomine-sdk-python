"""Live smoke tests for algorithms."""

import pytest

from unofficial_whattomine import AsyncWhatToMine

from ..assertions import check_metadata

pytestmark = pytest.mark.asyncio(loop_scope="session")


@pytest.mark.tier("free", "GET /algorithms")
async def test_async_list_algorithms(client: AsyncWhatToMine) -> None:
    result = await client.algorithms.list()
    check_metadata(result)
    assert result.data and result.data[0].param_name
