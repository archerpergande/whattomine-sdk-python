import json
from decimal import Decimal

import pytest

from tests.unit.support import MockAPI
from unofficial_whattomine import (
    AlgorithmSetting,
    AsyncWhatToMine,
    CalculationRequest,
    CalculationResponse,
)
from unofficial_whattomine.exceptions import InvalidRequestError


async def test_async_calculate(client: AsyncWhatToMine, api: MockAPI) -> None:
    api.respond(
        [
            {
                "id": 1,
                "tag": "BTC",
                "name": "Bitcoin",
                "estimated_rewards": 1,
                "estimated_rewards24": 1,
                "btc_revenue": 1,
                "btc_revenue24": 1,
                "revenue": 22,
                "revenue24": 22,
                "profit": -1.25,
                "profit24": -1,
            }
        ]
    )
    body = CalculationRequest(
        settings=[AlgorithmSetting(algorithm="sha", power=200, hashrate=10)], fee=0
    )
    result = await client.calculations.calculate(request=body)
    req = api.single_request("calculate", "POST")
    assert json.loads(req.content) == {
        "settings": [{"algorithm": "sha", "power": 200, "hashrate": 10}],
        "fee": 0,
    }
    assert isinstance(result, CalculationResponse)
    assert result.data[0].profit == Decimal("-1.25")


async def test_async_calculate_query(client: AsyncWhatToMine, api: MockAPI) -> None:
    api.respond([])
    settings = {"eth": "2000|100G|0.5", "sha": "300|5T"}
    result = await client.calculations.calculate_query(settings=settings, cost=0.12, fee=0)
    req = api.single_request("calculate")
    assert dict(req.url.params) == {
        "eth": "2000|100G|0.5",
        "sha": "300|5T",
        "cost": "0.12",
        "fee": "0",
    }
    assert not req.content
    assert isinstance(result, CalculationResponse)


async def test_async_optional_parameters(client: AsyncWhatToMine, api: MockAPI) -> None:
    api.respond([])
    await client.calculations.calculate_query(settings={"sha": "20|1G"})
    assert dict(api.single_request("calculate").url.params) == {"sha": "20|1G"}


@pytest.mark.parametrize(
    "settings",
    [
        {"fee": "1|2G"},
        {"CoST": "1|2G"},
        {"API_TOKEN": "1|2G"},
        {" ": "1|2G"},
        {"eth": "1"},
        {"eth": "1||3"},
        {"eth": "1|2G|3|4"},
    ],
)
async def test_async_invalid_shorthand(
    client: AsyncWhatToMine, api: MockAPI, settings: dict[str, str]
) -> None:
    with pytest.raises(InvalidRequestError):
        await client.calculations.calculate_query(settings=settings)
    assert not api.requests


async def test_async_invalid_fee(client: AsyncWhatToMine, api: MockAPI) -> None:
    with pytest.raises(InvalidRequestError):
        await client.calculations.calculate_query(settings={"eth": "1|2G"}, fee=101)
    assert not api.requests


async def test_async_revalidate_mutated_settings(client: AsyncWhatToMine, api: MockAPI) -> None:
    request = CalculationRequest(settings=[AlgorithmSetting(algorithm="eth", power=10, hashrate=1)])
    request.settings.clear()
    with pytest.raises(InvalidRequestError):
        await client.calculations.calculate(request=request)
    assert not api.requests
