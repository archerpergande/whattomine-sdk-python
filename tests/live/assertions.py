"""Shared response checks for live tests."""

from datetime import UTC

from unofficial_whattomine import RateLimitedResponse


def check_metadata(response: RateLimitedResponse) -> None:
    assert response.received_at.tzinfo == UTC
    quota = response.rate_limit
    assert quota.used + quota.remaining == quota.limit
