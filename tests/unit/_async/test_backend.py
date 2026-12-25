from datetime import UTC, datetime

import httpx2
import pytest

from tests.unit.support import MockAPI, quota_headers
from unofficial_whattomine import AlgorithmSetting, AsyncWhatToMine, CalculationRequest, RateLimit
from unofficial_whattomine.exceptions import (
    APIError,
    AuthenticationError,
    RateLimitExceededError,
    ResponseValidationError,
    SubscriptionRequiredError,
    TimeoutError,
    TransportError,
)


async def test_async_response_metadata(client: AsyncWhatToMine, api: MockAPI) -> None:
    api.outcomes.append(httpx2.Response(200, json=[], headers=quota_headers(100)))
    api.respond([])
    before = datetime.now(UTC)
    first = await client.coins.list()
    second = await client.coins.list()
    assert before <= first.received_at <= datetime.now(UTC)
    assert first.received_at.tzinfo == UTC
    assert first.rate_limit == RateLimit(limit=100, used=100, remaining=0)
    assert second.rate_limit == RateLimit(limit=100, used=1, remaining=99)


@pytest.mark.parametrize("key", ["Limit", "Used", "Remaining"])
@pytest.mark.parametrize("value", [None, "", "-1", "1.5", "invalid", "1_000"])
async def test_async_invalid_quota(
    client: AsyncWhatToMine, api: MockAPI, key: str, value: str | None
) -> None:
    headers = quota_headers()
    name = f"X-RateLimit-{key}"
    if value is None:
        del headers[name]
    else:
        headers[name] = value
    api.outcomes.append(httpx2.Response(200, json=[], headers=headers))
    with pytest.raises(ResponseValidationError, match="rate limit headers for GET /coins"):
        await client.coins.list()


async def test_async_incomplete_error_quota(client: AsyncWhatToMine, api: MockAPI) -> None:
    api.outcomes.append(httpx2.Response(401, headers={"X-RateLimit-Used": "1"}))
    with pytest.raises(AuthenticationError) as caught:
        await client.coins.list()
    assert not hasattr(caught.value, "rate_limit")


@pytest.mark.parametrize(
    ("status", "error"),
    [
        (301, APIError),
        (401, AuthenticationError),
        (402, SubscriptionRequiredError),
        (429, RateLimitExceededError),
        (500, APIError),
    ],
)
async def test_async_http_error(
    retry_client: AsyncWhatToMine, api: MockAPI, status: int, error: type[APIError]
) -> None:
    api.outcomes.append(
        httpx2.Response(
            status,
            text="private",
            headers={
                "Location": "https://other.test",
                "X-RateLimit-Limit": "30",
                "X-RateLimit-Used": "30",
                "X-RateLimit-Remaining": "0",
            },
        )
    )
    with pytest.raises(error) as caught:
        await retry_client.coins.list()
    exc = caught.value
    assert type(exc) is error
    assert exc.operation == "GET /coins"
    assert exc.status_code == status
    if isinstance(exc, RateLimitExceededError):
        assert exc.rate_limit == RateLimit(limit=30, used=30, remaining=0)
    else:
        assert not hasattr(exc, "rate_limit")
    assert "private" not in str(exc) and "secret" not in str(exc)
    api.single_request("coins")


@pytest.mark.parametrize("payload", [b"private", b'[{"name":"private"}]', b"{}"])
async def test_async_invalid_response(
    client: AsyncWhatToMine, api: MockAPI, payload: bytes
) -> None:
    api.outcomes.append(httpx2.Response(200, content=payload, headers=quota_headers()))
    with pytest.raises(ResponseValidationError, match="GET /coins") as caught:
        await client.coins.list()
    assert "private" not in str(caught.value)


@pytest.mark.parametrize(
    ("failure", "error"),
    [(httpx2.ReadTimeout, TimeoutError), (httpx2.ConnectError, TransportError)],
)
async def test_async_transport_failure(
    client: AsyncWhatToMine,
    api: MockAPI,
    failure: type[httpx2.HTTPError],
    error: type[TransportError],
) -> None:
    cause = failure("private")
    api.outcomes.append(cause)
    with pytest.raises(error) as caught:
        await client.coins.list()
    assert type(caught.value) is error
    assert caught.value.__cause__ is cause
    assert "private" not in str(caught.value)


async def test_async_retry_recovers(retry_client: AsyncWhatToMine, api: MockAPI) -> None:
    failed = httpx2.Response(503)
    api.outcomes.extend([httpx2.ConnectTimeout("timeout"), failed])
    api.respond([])
    assert (await retry_client.coins.list()).data == []
    assert failed.is_closed
    assert len(api.requests) == 3
    assert all(req.url == api.requests[0].url for req in api.requests)


async def test_async_retry_exhaustion(retry_client: AsyncWhatToMine, api: MockAPI) -> None:
    api.outcomes.extend([httpx2.Response(502), httpx2.Response(503), httpx2.Response(504)])
    with pytest.raises(APIError) as caught:
        await retry_client.algorithms.list()
    assert caught.value.status_code == 504
    assert len(api.requests) == 3


async def test_async_no_post_retry(retry_client: AsyncWhatToMine, api: MockAPI) -> None:
    api.outcomes.append(httpx2.Response(503))
    body = CalculationRequest(settings=[AlgorithmSetting(algorithm="eth", power=10, hashrate=1)])
    with pytest.raises(APIError):
        await retry_client.calculations.calculate(request=body)
    api.single_request("calculate", "POST")


@pytest.mark.parametrize(
    "headers", [{}, {"X-RateLimit-Used": "1"}, {**quota_headers(), "X-RateLimit-Remaining": "bad"}]
)
async def test_async_invalid_429_quota(
    retry_client: AsyncWhatToMine, api: MockAPI, headers: dict[str, str]
) -> None:
    api.outcomes.append(httpx2.Response(429, headers=headers))
    with pytest.raises(ResponseValidationError, match="rate limit headers") as caught:
        await retry_client.coins.list()
    cause = caught.value.__cause__
    assert isinstance(cause, APIError)
    assert cause.status_code == 429
    assert cause.operation == "GET /coins"
    api.single_request("coins")
