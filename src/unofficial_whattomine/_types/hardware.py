"""Device specifications shared by stock and custom GPUs and ASICs."""

from decimal import Decimal

from .._common.models import ResultModel


class HardwareAlgorithm(ResultModel):
    """Mining performance of one device for a supported algorithm.

    Attributes:
        name: Algorithm display name.
        hashrate: Hashes per second without a unit multiplier.
        power: Power consumption in watts.
    """

    name: str
    hashrate: Decimal
    power: Decimal


class Hardware(ResultModel):
    """Fields common to stock devices and account configurations.

    Attributes:
        id: Identifier within this hardware catalog.
        name: Device display name.
        algorithms: Reported hashrate and power for each configured algorithm.
    """

    id: int
    name: str
    algorithms: list[HardwareAlgorithm]
