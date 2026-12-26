"""Live smoke tests for asics."""

from decimal import Decimal

import pytest

from unofficial_whattomine import ASICsResponse, AsyncWhatToMine

from ..assertions import check_metadata

pytestmark = pytest.mark.asyncio(loop_scope="session")


@pytest.mark.tier("free", "GET /asics")
async def test_async_list_asics(asics: ASICsResponse) -> None:
    check_metadata(asics)
    assert asics.data and asics.data[0].name


@pytest.mark.tier("pro", "GET /asics/{id}/history")
async def test_async_asic_history(client: AsyncWhatToMine, asics: ASICsResponse) -> None:
    assert asics.data, "No ASIC ID available"
    result = await client.asics.history(asics.data[0].id)
    check_metadata(result)
    assert all(isinstance(row.revenue24_btc, Decimal) for row in result.data)
