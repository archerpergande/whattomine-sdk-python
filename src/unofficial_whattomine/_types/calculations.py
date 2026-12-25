"""Payloads and responses for profitability calculations."""

from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from .._common.models import RequestModel, ResultModel
from .._common.response import RateLimitedResponse

_Number = int | float
_Fee = Annotated[_Number, Field(ge=0, le=100)]


class AlgorithmSetting(RequestModel):
    """Performance inputs for one mining algorithm.

    Attributes:
        algorithm: Nonempty calculation identifier from Algorithm.param_name.
        power: Nonnegative power consumption in watts.
        hashrate: Nonnegative hashes per second without a unit suffix.
        fee: Optional pool fee from 0 to 100 percent overriding the global fee.
    """

    algorithm: str = Field(min_length=1)
    power: _Number = Field(ge=0)
    hashrate: _Number = Field(ge=0)
    fee: _Fee | None = None


class CalculationRequest(RequestModel):
    """Inputs for a structured profitability calculation.

    Omitted fields are left out of the JSON body. Passing None explicitly for
    an optional field sends JSON null.

    Attributes:
        settings: One or more algorithm configurations.
        cost: Nonnegative electricity cost, when specified.
        fee: Global pool fee from 0 to 100 percent. The service uses each
            coin's default if neither a global nor an algorithm fee is supplied.
    """

    settings: list[AlgorithmSetting] = Field(min_length=1)
    cost: _Number | None = Field(default=None, ge=0)
    fee: _Fee | None = None


class CalculationResult(ResultModel):
    """Profitability estimates for a single coin or NiceHash entry.

    Attributes:
        id: Entry ID. For a NICEHASH result, use this ID for NiceHash history.
        tag: Coin ticker or NICEHASH.
        name: Display name.
        estimated_rewards: Estimated mining rewards.
        estimated_rewards24: Estimated rewards over 24 hours.
        btc_revenue: Revenue estimate in BTC.
        btc_revenue24: Estimated 24-hour revenue in BTC.
        revenue: Revenue estimate reported by WhatToMine.
        revenue24: Estimated revenue over 24 hours.
        profit: Profit estimate reported by WhatToMine.
        profit24: Estimated profit over 24 hours.
    """

    id: int
    tag: str
    name: str
    estimated_rewards: Decimal
    estimated_rewards24: Decimal
    btc_revenue: Decimal
    btc_revenue24: Decimal
    revenue: Decimal
    revenue24: Decimal
    profit: Decimal
    profit24: Decimal


class CalculationResponse(RateLimitedResponse):
    """Profitability estimates returned by either calculation format.

    Attributes:
        data: Results for coins and NiceHash entries.
    """

    data: list[CalculationResult]


class _Query(BaseModel):
    """Numeric options and dynamic algorithm keys for the shorthand GET format.

    Attributes:
        settings: Algorithm identifiers mapped to unescaped shorthand inputs.
        cost: Electricity cost to include in the query, if supplied.
        fee: Global pool fee as a percentage from 0 to 100.
    """

    model_config = ConfigDict(strict=True, allow_inf_nan=False)
    settings: dict[str, str]
    cost: int | float | None
    fee: int | float | None = Field(ge=0, le=100)
