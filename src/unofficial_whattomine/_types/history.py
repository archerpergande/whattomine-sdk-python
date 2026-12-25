"""Revenue and statistics history for hardware, coins and NiceHash."""

from datetime import date as Date
from decimal import Decimal

from .._common.models import ResultModel
from .._common.response import RateLimitedResponse


class CoinReference(ResultModel):
    """Identity of the coin or NiceHash entry represented in a history record.

    Attributes:
        id: WhatToMine entry identifier.
        tag: Coin ticker or NICEHASH.
        name: Display name, when reported.
        algorithm: Mining algorithm, when reported.
    """

    id: int
    tag: str
    name: str | None = None
    algorithm: str | None = None


class RevenueHistoryEntry(ResultModel):
    """Revenue for one stock device on one day.

    Attributes:
        coin: Entry selected for this day. It can vary across unfiltered days.
        date: Observation date.
        revenue24_btc: Daily revenue in BTC.
        revenue24_usd: Daily revenue in USD.
    """

    coin: CoinReference
    date: Date
    revenue24_btc: Decimal
    revenue24_usd: Decimal


class StatsHistory(ResultModel):
    """Date bounds shared by coin and NiceHash history.

    Attributes:
        coin: Entry whose statistics were requested.
        min_date: Earliest available observation date.
        max_date: Latest available observation date.
        start_date: First day of the effective range after server adjustment.
        end_date: Last day of the effective range after server adjustment.
    """

    coin: CoinReference
    min_date: Date
    max_date: Date
    start_date: Date
    end_date: Date


class RevenueHistoryResponse(RateLimitedResponse):
    """Daily revenue for a stock GPU or ASIC.

    Attributes:
        data: Revenue observations for the selected hardware.
    """

    data: list[RevenueHistoryEntry]
