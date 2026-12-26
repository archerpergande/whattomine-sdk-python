"""Payloads and responses for mining algorithms."""

from .._common.models import ResultModel
from .._common.response import RateLimitedResponse


class Algorithm(ResultModel):
    """An algorithm supported by WhatToMine.

    Attributes:
        name: Display name.
        param_name: Identifier for AlgorithmSetting or a shorthand query key.
    """

    name: str
    param_name: str


class AlgorithmsResponse(RateLimitedResponse):
    """Catalog of supported mining algorithms.

    Attributes:
        data: Algorithm names and calculation identifiers.
    """

    data: list[Algorithm]
