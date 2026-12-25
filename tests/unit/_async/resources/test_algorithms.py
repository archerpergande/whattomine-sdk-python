from tests.unit.support import MockAPI
from unofficial_whattomine import (
    AlgorithmsResponse,
    AsyncWhatToMine,
)


async def test_async_list_algorithms(client: AsyncWhatToMine, api: MockAPI) -> None:
    api.respond([{"name": "Ethash", "param_name": "eth"}])
    result = await client.algorithms.list()
    api.single_request("algorithms")
    assert isinstance(result, AlgorithmsResponse)
    assert result.data[0].param_name == "eth"
