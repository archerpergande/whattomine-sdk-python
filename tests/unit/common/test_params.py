from datetime import UTC, datetime

import pytest

from unofficial_whattomine._common.params import date_params, history_params, validate_id
from unofficial_whattomine.exceptions import InvalidRequestError


@pytest.mark.parametrize("value", [True, 1.5, "../coins"])
def test_invalid_id(value: object) -> None:
    with pytest.raises(InvalidRequestError):
        validate_id(value)  # type: ignore[arg-type]


def test_invalid_tag() -> None:
    with pytest.raises(InvalidRequestError):
        history_params(123)  # type: ignore[arg-type]


def test_datetime_rejected_as_date() -> None:
    with pytest.raises(InvalidRequestError, match="end_date"):
        date_params(None, datetime(2024, 1, 1, tzinfo=UTC))
