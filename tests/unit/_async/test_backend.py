from datetime import UTC, datetime

import httpx2
import pytest

from tests.unit.support import MockAPI
from unofficial_whattomine import AlgorithmSetting, AsyncWhatToMine, CalculationRequest, RateLimit
from unofficial_whattomine.exceptions import (
    APIError,
    AuthenticationError,
    RateLimitError,
    ResponseValidationError,
    SubscriptionRequiredError,
    TimeoutError,
    TransportError,
)


async def test_async_response_metadata(client: AsyncWhatToMine, api: MockAPI) -> None:
    api.outcomes.append(
        httpx2.Response(
            200,
            json=[],
            headers={
                "x-ratelimit-limit": "bad",
                "X-RateLimit-Used": "-1",
                "X-RateLimit-Remaining": "0",
            },
        )
    )
    api.respond([])
    before = datetime.now(UTC)
    first = await client.coins.list()
    second = await client.coins.list()
    assert before <= first.received_at <= datetime.now(UTC)
    assert first.received_at.tzinfo == UTC
    assert first.rate_limit == RateLimit(limit=None, used=None, remaining=0)
    assert second.rate_limit == RateLimit(limit=None, used=None, remaining=None)


@pytest.mark.parametrize(
    ("status", "error"),
    [
        (301, APIError),
        (401, AuthenticationError),
        (402, SubscriptionRequiredError),
        (429, RateLimitError),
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
    assert exc.rate_limit == RateLimit(limit=30, used=30, remaining=0)
    assert "private" not in str(exc) and "secret" not in str(exc)
    api.single_request("coins")


@pytest.mark.parametrize("payload", [b"private", b'[{"name":"private"}]', b"{}"])
async def test_async_invalid_response(
    client: AsyncWhatToMine, api: MockAPI, payload: bytes
) -> None:
    api.outcomes.append(httpx2.Response(200, content=payload))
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
