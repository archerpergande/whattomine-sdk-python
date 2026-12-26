# Generated from tests/unit/_async/resources/test_coins.py. Do not edit directly.
from datetime import date
from decimal import Decimal

import httpx2

from tests.unit.support import MockAPI, quota_headers
from unofficial_whattomine import (
    CoinsResponse,
    CoinStatsHistoryResponse,
    WhatToMine,
)


def test_list_coins(client: WhatToMine, api: MockAPI) -> None:
    api.outcomes.append(
        httpx2.Response(
            200,
            headers=quota_headers(),
            content=(
                b'[{"id":1,"tag":"BTC","name":"Bitcoin","extra_field":true,'
                b'"exchanges":[{"name":"market","price":0.1234567890123456789}]}]'
            ),
        )
    )
    response = client.coins.list()
    assert not api.single_request("coins").url.query
    assert isinstance(response, CoinsResponse)
    (coin,) = response.data
    assert coin.tag == "BTC"
    assert coin.model_extra == {"extra_field": True}
    assert coin.exchanges[0].price == Decimal("0.1234567890123456789")


def test_coin_stats_history(client: WhatToMine, api: MockAPI) -> None:
    api.respond(
        {
            "coin": {"id": 42, "tag": "BTC"},
            "min_date": "2024-01-01",
            "max_date": "2025-01-01",
            "start_date": "2024-01-01",
            "end_date": "2024-01-02",
            "data": [{"date": "2024-01-01", "difficulty": 42, "nethash": 100}],
        }
    )
    result = client.coins.stats_history(42, start_date=date(2023, 12, 1), end_date=date(2024, 1, 2))
    req = api.single_request("coins/42/stats_history")
    assert dict(req.url.params) == {"start_date": "2023-12-01", "end_date": "2024-01-02"}
    assert isinstance(result, CoinStatsHistoryResponse)
    assert result.data.start_date == date(2024, 1, 1)
    assert result.data.data[0].difficulty == Decimal("42")
