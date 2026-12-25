"""Payloads and responses for custom GPUs."""

from .._common.response import Response
from .hardware import Hardware


class CustomGPU(Hardware):
    """A GPU configuration saved by the authenticated account.

    Attributes:
        manufacturer: Device manufacturer, when supplied.
    """

    manufacturer: str | None = None


class CustomGPUsResponse(Response):
    """Catalog of the account owner's custom GPUs.

    Attributes:
        data: Devices with per-algorithm performance figures.
    """

    data: list[CustomGPU]
