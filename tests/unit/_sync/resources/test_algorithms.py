# Generated from tests/unit/_async/resources/test_algorithms.py. Do not edit directly.
from tests.unit.support import MockAPI
from unofficial_whattomine import AlgorithmsResponse, WhatToMine


def test_list_algorithms(client: WhatToMine, api: MockAPI) -> None:
    api.respond([{"name": "Ethash", "param_name": "eth"}])
    result = client.algorithms.list()
    api.single_request("algorithms")
    assert isinstance(result, AlgorithmsResponse)
    assert result.data[0].param_name == "eth"
