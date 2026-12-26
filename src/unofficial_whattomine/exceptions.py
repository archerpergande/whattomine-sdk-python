"""Exceptions raised by both WhatToMine clients.

Catch APIError for HTTP failures and TransportError for failures while
sending or reading a request. Direct construction of a request model can
also raise pydantic.ValidationError.
"""

from ._common.response import RateLimit


class WhatToMineError(Exception):
    """Base class for exceptions raised by the SDK."""


class ConfigurationError(WhatToMineError):
    """Client options are invalid or the client has already closed."""


class InvalidRequestError(WhatToMineError):
    """The operation arguments failed validation before the request was sent."""


class TransportError(WhatToMineError):
    """The HTTP client failed to send a request or read its response."""


class TimeoutError(TransportError):
    """An HTTP phase exceeded its timeout."""


class ResponseValidationError(WhatToMineError):
    """A response has invalid required quota headers or an invalid payload."""


class APIError(WhatToMineError):
    """An HTTP response had an unexpected status code.

    Attributes:
        operation: HTTP method and relative path without query parameters.
        status_code: HTTP status returned by the service.
    """

    def __init__(self, operation: str, status_code: int):
        """Record the failed operation without including the response body.

        Args:
            operation: HTTP method and relative path.
            status_code: Status received from the service.
        """
        self.operation = operation
        self.status_code = status_code
        super().__init__(f"{operation} returned HTTP {status_code}")


class AuthenticationError(APIError):
    """The service rejected the API token (HTTP 401)."""


class SubscriptionRequiredError(APIError):
    """The subscription does not cover this operation (HTTP 402)."""


class RateLimitExceededError(APIError):
    """The account exhausted its monthly request quota (HTTP 429).

    Attributes:
        rate_limit: Monthly quota reported for the rejected request.
    """

    def __init__(self, operation: str, rate_limit: RateLimit) -> None:
        """Record the rejected operation and its complete quota snapshot."""
        super().__init__(operation, 429)
        self.rate_limit = rate_limit


__all__ = [
    "APIError",
    "AuthenticationError",
    "ConfigurationError",
    "InvalidRequestError",
    "RateLimitExceededError",
    "ResponseValidationError",
    "SubscriptionRequiredError",
    "TimeoutError",
    "TransportError",
    "WhatToMineError",
]
