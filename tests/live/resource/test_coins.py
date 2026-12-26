"""Live smoke tests for coins."""

import pytest

from unofficial_whattomine import AsyncWhatToMine, CoinsResponse

from ..assertions import check_metadata

pytestmark = pytest.mark.asyncio(loop_scope="session")


@pytest.mark.tier("free", "GET /coins")
async def test_async_list_coins(coins: CoinsResponse) -> None:
    check_metadata(coins)
    assert coins.data and coins.data[0].tag


@pytest.mark.tier("business", "GET /coins/{id}/stats_history")
async def test_async_coin_stats_history(client: AsyncWhatToMine, coins: CoinsResponse) -> None:
    assert coins.data, "No coin ID available"
    coin_id = coins.data[0].id
    result = await client.coins.stats_history(coin_id)
    check_metadata(result)
    assert result.data.coin.id == coin_id
    assert result.data.start_date <= result.data.end_date
