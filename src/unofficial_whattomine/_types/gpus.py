"""Payloads and responses for stock GPUs."""

from datetime import date as Date

from .._common.response import RateLimitedResponse
from .hardware import Hardware


class GPU(Hardware):
    """A stock graphics card with per-algorithm performance figures.

    Attributes:
        release_date: Date the GPU was released, when known.
    """

    release_date: Date | None = None


class GPUsResponse(RateLimitedResponse):
    """Catalog of available stock GPUs.

    Attributes:
        data: Devices with per-algorithm performance figures.
    """

    data: list[GPU]
