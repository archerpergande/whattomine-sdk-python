from datetime import date
from decimal import Decimal

from tests.unit.support import MockAPI
from unofficial_whattomine import (
    ASICsResponse,
    AsyncWhatToMine,
    CustomASICsResponse,
    CustomGPUsResponse,
    GPUsResponse,
    RevenueHistoryResponse,
)


async def test_async_list_gpus(client: AsyncWhatToMine, api: MockAPI) -> None:
    api.respond(
        [
            {
                "id": 1,
                "name": "Device",
                "algorithms": [{"name": "SHA256", "hashrate": 1.5, "power": 200}],
            }
        ]
    )
    response = await client.gpus.list()
    api.single_request("gpus")
    assert isinstance(response, GPUsResponse)
    assert response.data[0].algorithms[0].hashrate == Decimal("1.5")


async def test_async_list_asics(client: AsyncWhatToMine, api: MockAPI) -> None:
    api.respond(
        [
            {
                "id": 1,
                "name": "Device",
                "algorithms": [{"name": "SHA256", "hashrate": 1.5, "power": 200}],
            }
        ]
    )
    response = await client.asics.list()
    api.single_request("asics")
    assert isinstance(response, ASICsResponse)
    assert response.data[0].algorithms[0].hashrate == Decimal("1.5")


async def test_async_list_custom_gpus(client: AsyncWhatToMine, api: MockAPI) -> None:
    api.respond(
        [
            {
                "id": 1,
                "name": "Device",
                "algorithms": [{"name": "SHA256", "hashrate": 1.5, "power": 200}],
            }
        ]
    )
    response = await client.custom_gpus.list()
    api.single_request("custom_gpus")
    assert isinstance(response, CustomGPUsResponse)
    assert response.data[0].algorithms[0].hashrate == Decimal("1.5")


async def test_async_list_custom_asics(client: AsyncWhatToMine, api: MockAPI) -> None:
    api.respond(
        [
            {
                "id": 1,
                "name": "Device",
                "algorithms": [{"name": "SHA256", "hashrate": 1.5, "power": 200}],
            }
        ]
    )
    response = await client.custom_asics.list()
    api.single_request("custom_asics")
    assert isinstance(response, CustomASICsResponse)
    assert response.data[0].algorithms[0].hashrate == Decimal("1.5")


async def test_async_gpu_history(client: AsyncWhatToMine, api: MockAPI) -> None:
    api.respond(
        [
            {
                "coin": {"id": 1, "tag": "ETC"},
                "date": "2024-01-01",
                "revenue24_btc": 0.001,
                "revenue24_usd": 10,
            }
        ]
    )
    response = await client.gpus.history(15, coin_tag="ETC")
    req = api.single_request("gpus/15/history")
    assert dict(req.url.params) == {"coin_tag": "ETC"}
    assert isinstance(response, RevenueHistoryResponse)
    assert response.data[0].date == date(2024, 1, 1)
    assert response.data[0].coin.tag == "ETC"


async def test_async_asic_history(client: AsyncWhatToMine, api: MockAPI) -> None:
    api.respond([])
    response = await client.asics.history(16)
    assert not api.single_request("asics/16/history").url.query
    assert isinstance(response, RevenueHistoryResponse)
    assert response.data == []
