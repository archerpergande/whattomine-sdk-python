"""Payloads and responses for stock ASICs."""

from datetime import date as Date

from .._common.response import RateLimitedResponse
from .hardware import Hardware


class ASIC(Hardware):
    """A stock ASIC miner with per-algorithm performance figures.

    Attributes:
        release_date: Release date, when known.
        manufacturer: Hardware manufacturer.
        model: Model name shared by related variants.
        variant: Specific version of the miner, when reported.
    """

    release_date: Date | None = None
    manufacturer: str | None = None
    model: str | None = None
    variant: str | None = None


class ASICsResponse(RateLimitedResponse):
    """Catalog of available stock ASIC miners.

    Attributes:
        data: Devices with per-algorithm performance figures.
    """

    data: list[ASIC]
