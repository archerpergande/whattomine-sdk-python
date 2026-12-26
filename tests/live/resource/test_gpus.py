"""Live smoke tests for gpus."""

from decimal import Decimal

import pytest

from unofficial_whattomine import AsyncWhatToMine, GPUsResponse

from ..assertions import check_metadata

pytestmark = pytest.mark.asyncio(loop_scope="session")


@pytest.mark.tier("free", "GET /gpus")
async def test_async_list_gpus(gpus: GPUsResponse) -> None:
    check_metadata(gpus)
    assert gpus.data and gpus.data[0].name


@pytest.mark.tier("pro", "GET /gpus/{id}/history")
async def test_async_gpu_history(client: AsyncWhatToMine, gpus: GPUsResponse) -> None:
    assert gpus.data, "No GPU ID available"
    result = await client.gpus.history(gpus.data[0].id)
    check_metadata(result)
    assert all(isinstance(row.revenue24_btc, Decimal) for row in result.data)
