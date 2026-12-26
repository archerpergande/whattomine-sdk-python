import pytest
from pydantic import ValidationError

from unofficial_whattomine import AlgorithmSetting, CalculationRequest


@pytest.mark.parametrize(
    "overrides",
    [
        {"power": -1},
        {"hashrate": float("inf")},
        {"algorithm": ""},
        {"fee": 101},
        {"fee": -1},
        {"power": "1"},
        {"power": True},
        {"unknown": 1},
    ],
)
def test_setting_validation(overrides: dict[str, object]) -> None:
    with pytest.raises(ValidationError):
        AlgorithmSetting.model_validate(
            {"algorithm": "eth", "power": 1, "hashrate": 10, **overrides}
        )


def test_request_validation() -> None:
    with pytest.raises(ValidationError):
        CalculationRequest(settings=[])
    setting = AlgorithmSetting(algorithm="eth", power=0, hashrate=0, fee=100)
    request = CalculationRequest(settings=[setting], cost=0, fee=0)
    with pytest.raises(ValidationError):
        request.cost = -1
    assert request.cost == 0
