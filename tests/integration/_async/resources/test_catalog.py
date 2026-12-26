from datetime import date
from decimal import Decimal

from unofficial_whattomine import (
    AlgorithmsResponse,
    ASICsResponse,
    AsyncWhatToMine,
    CoinsResponse,
    CustomASICsResponse,
    CustomGPUsResponse,
    GPUsResponse,
    RateLimit,
)


async def test_async_list_algorithms(client: AsyncWhatToMine) -> None:
    result = await client.algorithms.list()
    assert isinstance(result, AlgorithmsResponse)
    assert result.data[0].param_name == "eqa"
    assert result.rate_limit == RateLimit(limit=10000, used=150, remaining=9850)


async def test_async_list_coins(client: AsyncWhatToMine) -> None:
    result = await client.coins.list()
    assert isinstance(result, CoinsResponse)
    assert result.data[0].tag == "ALPH"
    assert result.data[0].default_fee == Decimal("1")


async def test_async_list_gpus(client: AsyncWhatToMine) -> None:
    result = await client.gpus.list()
    assert isinstance(result, GPUsResponse)
    assert result.data[0].release_date == date(2022, 10, 12)


async def test_async_list_asics(client: AsyncWhatToMine) -> None:
    result = await client.asics.list()
    assert isinstance(result, ASICsResponse)
    assert result.data[0].manufacturer == "Bitmain"


async def test_async_list_custom_asics(client: AsyncWhatToMine) -> None:
    result = await client.custom_asics.list()
    assert isinstance(result, CustomASICsResponse)
    assert result.data[0].based_on_asic_id == 1


async def test_async_list_custom_gpus(client: AsyncWhatToMine) -> None:
    result = await client.custom_gpus.list()
    assert isinstance(result, CustomGPUsResponse)
    assert result.data[0].algorithms[0].hashrate == Decimal("60000000.0")
