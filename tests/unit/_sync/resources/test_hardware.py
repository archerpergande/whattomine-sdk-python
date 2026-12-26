# Generated from tests/unit/_async/resources/test_hardware.py. Do not edit directly.
from datetime import date
from decimal import Decimal

from tests.unit.support import MockAPI
from unofficial_whattomine import (
    ASICsResponse,
    CustomASICsResponse,
    CustomGPUsResponse,
    GPUsResponse,
    RevenueHistoryResponse,
    WhatToMine,
)


def test_list_gpus(client: WhatToMine, api: MockAPI) -> None:
    api.respond(
        [
            {
                "id": 1,
                "name": "Device",
                "algorithms": [{"name": "SHA256", "hashrate": 1.5, "power": 200}],
            }
        ]
    )
    response = client.gpus.list()
    api.single_request("gpus")
    assert isinstance(response, GPUsResponse)
    assert response.data[0].algorithms[0].hashrate == Decimal("1.5")


def test_list_asics(client: WhatToMine, api: MockAPI) -> None:
    api.respond(
        [
            {
                "id": 1,
                "name": "Device",
                "algorithms": [{"name": "SHA256", "hashrate": 1.5, "power": 200}],
            }
        ]
    )
    response = client.asics.list()
    api.single_request("asics")
    assert isinstance(response, ASICsResponse)
    assert response.data[0].algorithms[0].hashrate == Decimal("1.5")


def test_list_custom_gpus(client: WhatToMine, api: MockAPI) -> None:
    api.respond(
        [
            {
                "id": 1,
                "name": "Device",
                "algorithms": [{"name": "SHA256", "hashrate": 1.5, "power": 200}],
            }
        ]
    )
    response = client.custom_gpus.list()
    api.single_request("custom_gpus")
    assert isinstance(response, CustomGPUsResponse)
    assert response.data[0].algorithms[0].hashrate == Decimal("1.5")


def test_list_custom_asics(client: WhatToMine, api: MockAPI) -> None:
    api.respond(
        [
            {
                "id": 1,
                "name": "Device",
                "algorithms": [{"name": "SHA256", "hashrate": 1.5, "power": 200}],
            }
        ]
    )
    response = client.custom_asics.list()
    api.single_request("custom_asics")
    assert isinstance(response, CustomASICsResponse)
    assert response.data[0].algorithms[0].hashrate == Decimal("1.5")


def test_gpu_history(client: WhatToMine, api: MockAPI) -> None:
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
    response = client.gpus.history(15, coin_tag="ETC")
    req = api.single_request("gpus/15/history")
    assert dict(req.url.params) == {"coin_tag": "ETC"}
    assert isinstance(response, RevenueHistoryResponse)
    assert response.data[0].date == date(2024, 1, 1)
    assert response.data[0].coin.tag == "ETC"


def test_asic_history(client: WhatToMine, api: MockAPI) -> None:
    api.respond([])
    response = client.asics.history(16)
    assert not api.single_request("asics/16/history").url.query
    assert isinstance(response, RevenueHistoryResponse)
    assert response.data == []
