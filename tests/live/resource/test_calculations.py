"""Live smoke tests for calculations."""

from decimal import Decimal

import pytest

from unofficial_whattomine import AsyncWhatToMine, CalculationResponse

from ..assertions import check_metadata

pytestmark = pytest.mark.asyncio(loop_scope="session")


@pytest.mark.tier("free", "GET /calculate")
async def test_async_calculate_query(client: AsyncWhatToMine) -> None:
    result = await client.calculations.calculate_query(
        settings={"sha256": "3500|110T", "eth": "2000|100G|0.5"}, cost=0.10, fee=0
    )
    check_metadata(result)
    assert result.data and isinstance(result.data[0].profit, Decimal)


@pytest.mark.tier("free", "POST /calculate")
async def test_async_calculate(calculation: CalculationResponse) -> None:
    check_metadata(calculation)
    assert calculation.data and isinstance(calculation.data[0].revenue, Decimal)
