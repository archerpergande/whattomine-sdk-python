"""Access the WhatToMine v1 API with synchronous or asynchronous clients.

Import clients and models directly from this package. Each successful call
returns a typed response with a payload, a receipt time and monthly quota
information. Catch exceptions.WhatToMineError for SDK failures.
"""

from . import exceptions
from ._async.client import AsyncWhatToMine
from ._common import RateLimit, RateLimitedResponse, Response
from ._sync.client import WhatToMine
from ._types.algorithms import Algorithm, AlgorithmsResponse
from ._types.asics import ASIC, ASICsResponse
from ._types.calculations import (
    AlgorithmSetting,
    CalculationRequest,
    CalculationResponse,
    CalculationResult,
)
from ._types.coins import (
    Coin,
    CoinsResponse,
    CoinStat,
    CoinStatsHistory,
    CoinStatsHistoryResponse,
    Exchange,
)
from ._types.custom_asics import CustomASIC, CustomASICsResponse
from ._types.custom_gpus import CustomGPU, CustomGPUsResponse
from ._types.gpus import GPU, GPUsResponse
from ._types.hardware import HardwareAlgorithm
from ._types.history import (
    CoinReference,
    RevenueHistoryEntry,
    RevenueHistoryResponse,
)
from ._types.nicehash import (
    NiceHashStat,
    NiceHashStatsHistory,
    NiceHashStatsHistoryResponse,
)

__all__ = [
    "ASIC",
    "GPU",
    "ASICsResponse",
    "Algorithm",
    "AlgorithmSetting",
    "AlgorithmsResponse",
    "AsyncWhatToMine",
    "CalculationRequest",
    "CalculationResponse",
    "CalculationResult",
    "Coin",
    "CoinReference",
    "CoinStat",
    "CoinStatsHistory",
    "CoinStatsHistoryResponse",
    "CoinsResponse",
    "CustomASIC",
    "CustomASICsResponse",
    "CustomGPU",
    "CustomGPUsResponse",
    "Exchange",
    "GPUsResponse",
    "HardwareAlgorithm",
    "NiceHashStat",
    "NiceHashStatsHistory",
    "NiceHashStatsHistoryResponse",
    "RateLimit",
    "RateLimitedResponse",
    "Response",
    "RevenueHistoryEntry",
    "RevenueHistoryResponse",
    "WhatToMine",
    "exceptions",
]
