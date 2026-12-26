"""Payloads and responses for NiceHash statistics."""

from datetime import date as Date
from decimal import Decimal

from .._common.models import ResultModel
from .._common.response import RateLimitedResponse
from .history import StatsHistory


class NiceHashStat(ResultModel):
    """Daily averages for one NiceHash entry.

    Attributes:
        date: Observation date.
        speed: Average speed in hashes per second over 24 hours.
        price: Average price in BTC per day.
    """

    date: Date
    speed: Decimal
    price: Decimal


class NiceHashStatsHistory(StatsHistory):
    """Available dates and daily NiceHash speed and price statistics.

    Attributes:
        data: Observations within the effective date range.
    """

    data: list[NiceHashStat]


class NiceHashStatsHistoryResponse(RateLimitedResponse):
    """Result of a NiceHash statistics history request.

    Attributes:
        data: History object containing the date bounds and daily observations.
    """

    data: NiceHashStatsHistory
