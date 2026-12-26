"""Payloads and responses for custom ASICs."""

from .._common.response import RateLimitedResponse
from .hardware import Hardware


class CustomASIC(Hardware):
    """An ASIC configuration saved by the authenticated account.

    Attributes:
        manufacturer: Device manufacturer, when supplied.
        based_on_asic_id: Stock ASIC ID, or None for a configuration created
            from scratch.
    """

    manufacturer: str | None = None
    based_on_asic_id: int | None = None


class CustomASICsResponse(RateLimitedResponse):
    """Catalog of the account owner's custom ASICs.

    Attributes:
        data: Devices with per-algorithm performance figures.
    """

    data: list[CustomASIC]
