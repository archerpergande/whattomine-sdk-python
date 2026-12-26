"""Live smoke tests for nicehash."""

import pytest

from unofficial_whattomine import AsyncWhatToMine, CalculationResponse

from ..assertions import check_metadata

pytestmark = pytest.mark.asyncio(loop_scope="session")


@pytest.mark.tier("business", "GET /nicehash/{id}/stats_history")
async def test_async_nicehash_stats_history(
    client: AsyncWhatToMine, calculation: CalculationResponse
) -> None:
    entry = next((row for row in calculation.data if row.tag == "NICEHASH"), None)
    if entry is None:
        pytest.skip("POST /calculate returned no NICEHASH ID")
    result = await client.nicehash.stats_history(entry.id)
    check_metadata(result)
    assert result.data.coin.id == entry.id
    assert result.data.start_date <= result.data.end_date
