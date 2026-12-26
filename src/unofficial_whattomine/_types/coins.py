"""Payloads and responses for coins."""

from datetime import date as Date
from datetime import datetime
from decimal import Decimal

from pydantic import Field

from .._common.models import ResultModel
from .._common.response import RateLimitedResponse
from .history import StatsHistory


class Exchange(ResultModel):
    """Price and volume reported by one exchange.

    Attributes:
        name: Exchange name.
        last_update: Timestamp of the most recent update.
        price: Current exchange price.
        price24: Price for the API's 24-period window.
        price3: Price for the API's 3-period window.
        price7: Price for the API's 7-period window.
        price14: Price for the API's 14-period window.
        price30: Price for the API's 30-period window.
        volume: Exchange volume.
    """

    name: str
    last_update: datetime | None = None
    price: Decimal | None = None
    price24: Decimal | None = None
    price3: Decimal | None = None
    price7: Decimal | None = None
    price14: Decimal | None = None
    price30: Decimal | None = None
    volume: Decimal | None = None


class Coin(ResultModel):
    """An active coin with network data and exchange quotes.

    Attributes:
        id: Identifier for coin statistics history.
        tag: Coin ticker used to filter hardware revenue history.
        name: Coin display name.
        algorithm: Mining algorithm name.
        algo_param_name: Algorithm identifier used in calculation requests.
        lagging: Whether the service flags the coin as lagging.
        testing: Whether the service flags the coin as under test.
        default_fee: Fee percentage used when no explicit fee is supplied.
        last_update: Timestamp of the latest network update.
        nethash: Network hashrate in hashes per second.
        last_block: Latest block number.
        difficulty: Current network difficulty.
        difficulty24: Difficulty for the API's 24-period window.
        difficulty3: Difficulty for the API's 3-period window.
        difficulty7: Difficulty for the API's 7-period window.
        difficulty14: Difficulty for the API's 14-period window.
        difficulty30: Difficulty for the API's 30-period window.
        exchanges: Price and volume observations grouped by exchange.
    """

    id: int
    tag: str
    name: str
    algorithm: str | None = None
    algo_param_name: str | None = None
    lagging: bool | None = None
    testing: bool | None = None
    default_fee: Decimal | None = None
    last_update: datetime | None = None
    nethash: Decimal | None = None
    last_block: int | None = None
    difficulty: Decimal | None = None
    difficulty24: Decimal | None = None
    difficulty3: Decimal | None = None
    difficulty7: Decimal | None = None
    difficulty14: Decimal | None = None
    difficulty30: Decimal | None = None
    exchanges: list[Exchange] = Field(default_factory=list)


class CoinStat(ResultModel):
    """Daily network statistics for a coin.

    Attributes:
        date: Observation date.
        difficulty: Network difficulty for the day.
        nethash: Network hashrate in hashes per second.
    """

    date: Date
    difficulty: Decimal
    nethash: Decimal


class CoinStatsHistory(StatsHistory):
    """Available dates and daily coin network statistics.

    Attributes:
        data: Observations within the effective date range.
    """

    data: list[CoinStat]


class CoinsResponse(RateLimitedResponse):
    """Catalog of active coins.

    Attributes:
        data: Coins with network and exchange data.
    """

    data: list[Coin]


class CoinStatsHistoryResponse(RateLimitedResponse):
    """Result of a Coin statistics history request.

    Attributes:
        data: History object containing the date bounds and daily observations.
    """

    data: CoinStatsHistory
