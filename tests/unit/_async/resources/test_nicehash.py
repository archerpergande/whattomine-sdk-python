from decimal import Decimal

from tests.unit.support import MockAPI
from unofficial_whattomine import (
    AsyncWhatToMine,
    NiceHashStatsHistoryResponse,
)


async def test_async_nicehash_stats_history(client: AsyncWhatToMine, api: MockAPI) -> None:
    api.respond(
        {
            "coin": {"id": 7, "tag": "NICEHASH"},
            "min_date": "2024-01-01",
            "max_date": "2025-01-01",
            "start_date": "2024-01-01",
            "end_date": "2024-01-02",
            "data": [{"date": "2024-01-01", "speed": 75, "price": 0.1}],
        }
    )
    result = await client.nicehash.stats_history(7)
    assert not api.single_request("nicehash/7/stats_history").url.query
    assert isinstance(result, NiceHashStatsHistoryResponse)
    assert result.data.data[0].price == Decimal("0.1")
