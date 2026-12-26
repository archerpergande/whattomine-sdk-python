# Generated from tests/integration/_async/resources/test_catalog.py. Do not edit directly.
from datetime import date
from decimal import Decimal

from unofficial_whattomine import (
    AlgorithmsResponse,
    ASICsResponse,
    CoinsResponse,
    CustomASICsResponse,
    CustomGPUsResponse,
    GPUsResponse,
    RateLimit,
    WhatToMine,
)


def test_list_algorithms(client: WhatToMine) -> None:
    result = client.algorithms.list()
    assert isinstance(result, AlgorithmsResponse)
    assert result.data[0].param_name == "eqa"
    assert result.rate_limit == RateLimit(limit=10000, used=150, remaining=9850)


def test_list_coins(client: WhatToMine) -> None:
    result = client.coins.list()
    assert isinstance(result, CoinsResponse)
    assert result.data[0].tag == "ALPH"
    assert result.data[0].default_fee == Decimal("1")


def test_list_gpus(client: WhatToMine) -> None:
    result = client.gpus.list()
    assert isinstance(result, GPUsResponse)
    assert result.data[0].release_date == date(2022, 10, 12)


def test_list_asics(client: WhatToMine) -> None:
    result = client.asics.list()
    assert isinstance(result, ASICsResponse)
    assert result.data[0].manufacturer == "Bitmain"


def test_list_custom_asics(client: WhatToMine) -> None:
    result = client.custom_asics.list()
    assert isinstance(result, CustomASICsResponse)
    assert result.data[0].based_on_asic_id == 1


def test_list_custom_gpus(client: WhatToMine) -> None:
    result = client.custom_gpus.list()
    assert isinstance(result, CustomGPUsResponse)
    assert result.data[0].algorithms[0].hashrate == Decimal("60000000.0")
