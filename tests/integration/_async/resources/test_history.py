from datetime import date
from decimal import Decimal

from unofficial_whattomine import (
    AsyncWhatToMine,
    CoinStatsHistoryResponse,
    NiceHashStatsHistoryResponse,
    RevenueHistoryResponse,
)


async def test_async_gpu_history(client: AsyncWhatToMine) -> None:
    result = await client.gpus.history(1, coin_tag="ETH")
    assert isinstance(result, RevenueHistoryResponse)
    assert result.data[0].coin.tag == "ETH"
    assert result.data[0].revenue24_btc == Decimal("0.00045123")


async def test_async_asic_history(client: AsyncWhatToMine) -> None:
    result = await client.asics.history(1, coin_tag="BTC")
    assert isinstance(result, RevenueHistoryResponse)
    assert result.data[0].coin.tag == "BTC"
    assert result.data[0].revenue24_usd == Decimal("128.75")


async def test_async_coin_stats_history(client: AsyncWhatToMine) -> None:
    result = await client.coins.stats_history(
        1, start_date=date(2025, 12, 1), end_date=date(2025, 12, 31)
    )
    assert isinstance(result, CoinStatsHistoryResponse)
    assert result.data.coin.tag == "BTC"
    assert result.data.data[0].date == date(2025, 12, 1)


async def test_async_nicehash_stats_history(client: AsyncWhatToMine) -> None:
    result = await client.nicehash.stats_history(1)
    assert isinstance(result, NiceHashStatsHistoryResponse)
    assert result.data.coin.tag == "NICEHASH"
    assert result.data.data[0].price == Decimal("0.0058137657488597835")
