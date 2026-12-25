# Generated from tests/integration/_async/test_errors.py. Do not edit directly.
from datetime import date

import pytest

from tests.integration.mock import MockServer
from unofficial_whattomine import RateLimit, WhatToMine
from unofficial_whattomine.exceptions import (
    AuthenticationError,
    RateLimitExceededError,
    SubscriptionRequiredError,
)


def test_authentication(client: WhatToMine, mock_server: MockServer) -> None:
    mock_server.register(
        "GET",
        "/algorithms",
        status=401,
        body={"error": "unauthorized"},
        match={"headers": {"Authorization": "Token test-only"}},
    )
    with pytest.raises(AuthenticationError) as exc:
        client.algorithms.list()
    assert exc.value.status_code == 401
    assert exc.value.operation == "GET /algorithms"


def test_subscription_required(client: WhatToMine, mock_server: MockServer) -> None:
    mock_server.register(
        "GET",
        "/coins/{id}/stats_history",
        status=402,
        body={"error": "business subscription required"},
        match={"params": {"id": "42"}, "query": {"start_date": "2025-12-01"}},
    )
    with pytest.raises(SubscriptionRequiredError) as exc:
        client.coins.stats_history(42, start_date=date(2025, 12, 1))
    assert exc.value.status_code == 402


def test_rate_limit_recovery(client: WhatToMine, mock_server: MockServer) -> None:
    mock_server.register(
        "GET",
        "/algorithms",
        status=429,
        headers={
            "X-RateLimit-Limit": "1000",
            "X-RateLimit-Used": "1000",
            "X-RateLimit-Remaining": "0",
        },
    )
    with pytest.raises(RateLimitExceededError) as exc:
        client.algorithms.list()
    assert exc.value.rate_limit == RateLimit(limit=1000, used=1000, remaining=0)
    # The first request must not have retried and consumed the default response.
    response = client.algorithms.list()
    assert response.rate_limit.remaining == 9850
