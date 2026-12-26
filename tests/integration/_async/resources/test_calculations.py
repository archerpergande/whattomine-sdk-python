from decimal import Decimal

import pytest

from tests.integration.mock import MockServer
from unofficial_whattomine import (
    AlgorithmSetting,
    AsyncWhatToMine,
    CalculationRequest,
    CalculationResponse,
)
from unofficial_whattomine.exceptions import RateLimitExceededError

EXHAUSTED = {
    "X-RateLimit-Limit": "100",
    "X-RateLimit-Used": "100",
    "X-RateLimit-Remaining": "0",
}


async def test_async_calculate_query(client: AsyncWhatToMine, mock_server: MockServer) -> None:
    # The v1.0.0 strict mock accepts only the formally declared cost and fee keys.
    mock_server.register(
        "GET",
        "/calculate",
        status=429,
        headers=EXHAUSTED,
        match={"query": {"cost": "0.12", "fee": "0"}},
    )
    with pytest.raises(RateLimitExceededError):
        await client.calculations.calculate_query(settings={}, cost=0.12, fee=0)
    result = await client.calculations.calculate_query(settings={}, cost=0.12, fee=0)
    assert isinstance(result, CalculationResponse)
    assert result.data[0].profit == Decimal("112.78")


async def test_async_calculate(client: AsyncWhatToMine, mock_server: MockServer) -> None:
    request = CalculationRequest(
        cost=0.1,
        fee=1,
        settings=[
            AlgorithmSetting(algorithm="sha256", power=3500, hashrate=110_000_000_000_000, fee=0.5)
        ],
    )
    mock_server.register(
        "POST",
        "/calculate",
        status=429,
        headers=EXHAUSTED,
        match={
            "body": {
                "cost": 0.1,
                "fee": 1,
                "settings": [
                    {
                        "algorithm": "sha256",
                        "power": 3500,
                        "hashrate": 110_000_000_000_000,
                        "fee": 0.5,
                    }
                ],
            }
        },
    )
    with pytest.raises(RateLimitExceededError):
        await client.calculations.calculate(request=request)
    result = await client.calculations.calculate(request=request)
    assert isinstance(result, CalculationResponse)
    assert result.data[0].btc_revenue == Decimal("0.03115865")
