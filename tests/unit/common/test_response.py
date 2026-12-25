from datetime import UTC, datetime

import httpx2
import pytest
from pydantic import ValidationError

from unofficial_whattomine import CoinsResponse, RateLimit, RateLimitedResponse, Response
from unofficial_whattomine._async import backend as async_backend
from unofficial_whattomine._sync import backend as sync_backend


@pytest.mark.parametrize("field", ["limit", "used", "remaining"])
@pytest.mark.parametrize("invalid", [None, -1, True, "1", 1.0])
def test_rate_limit_requires_nonnegative_integers(field: str, invalid: object) -> None:
    with pytest.raises(ValidationError):
        RateLimit.model_validate({"limit": 1, "used": 1, "remaining": 0, field: invalid})


def test_rate_limit_schema() -> None:
    schema = RateLimit.model_json_schema()
    assert set(schema["required"]) == {"limit", "used", "remaining"}
    for field in schema["properties"].values():
        assert field["type"] == "integer"
        assert field["minimum"] == 0


def test_response_hierarchy() -> None:
    assert set(Response.model_fields) == {"received_at"}
    assert issubclass(CoinsResponse, RateLimitedResponse)
    assert issubclass(RateLimitedResponse, Response)
    assert RateLimitedResponse.model_fields["rate_limit"].is_required()


def test_response_without_quota() -> None:
    class PlainResponse(Response):
        data: str

    received_at = datetime.now(UTC)
    for backend in (async_backend, sync_backend):
        result = backend.decode(
            backend.Request("plain"), httpx2.Response(200, json="ok"), PlainResponse, received_at
        )
        assert result.model_dump() == {"received_at": received_at, "data": "ok"}
