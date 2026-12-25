# Generated from tests/integration/_async/resources/test_history.py. Do not edit directly.
from datetime import date
from decimal import Decimal

from unofficial_whattomine import (
    CoinStatsHistoryResponse,
    NiceHashStatsHistoryResponse,
    RevenueHistoryResponse,
    WhatToMine,
)


def test_gpu_history(client: WhatToMine) -> None:
    result = client.gpus.history(1, coin_tag="ETH")
    assert isinstance(result, RevenueHistoryResponse)
    assert result.data[0].coin.tag == "ETH"
    assert result.data[0].revenue24_btc == Decimal("0.00045123")


def test_asic_history(client: WhatToMine) -> None:
    result = client.asics.history(1, coin_tag="BTC")
    assert isinstance(result, RevenueHistoryResponse)
    assert result.data[0].coin.tag == "BTC"
    assert result.data[0].revenue24_usd == Decimal("128.75")


def test_coin_stats_history(client: WhatToMine) -> None:
    result = client.coins.stats_history(
        1, start_date=date(2025, 12, 1), end_date=date(2025, 12, 31)
    )
    assert isinstance(result, CoinStatsHistoryResponse)
    assert result.data.coin.tag == "BTC"
    assert result.data.data[0].date == date(2025, 12, 1)


def test_nicehash_stats_history(client: WhatToMine) -> None:
    result = client.nicehash.stats_history(1)
    assert isinstance(result, NiceHashStatsHistoryResponse)
    assert result.data.coin.tag == "NICEHASH"
    assert result.data.data[0].price == Decimal("0.0058137657488597835")
