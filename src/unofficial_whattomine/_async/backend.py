"""Asynchronous HTTP requests, response parsing and error translation."""

import asyncio
import json
from contextlib import aclosing
from dataclasses import dataclass, field
from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation
from typing import Any, Literal, TypeVar

import httpx2

from .._common.response import RateLimit, Response
from .._common.retry import retry_delay
from .._common.settings import Settings
from ..exceptions import (
    APIError,
    AuthenticationError,
    ConfigurationError,
    RateLimitError,
    ResponseValidationError,
    SubscriptionRequiredError,
    TimeoutError,
    TransportError,
)

T = TypeVar("T", bound=Response)


@dataclass(frozen=True)
class Request:
    """Validated inputs for a single API operation.

    Attributes:
        path: Endpoint path relative to the configured API root.
        method: GET for reads or POST for a structured calculation.
        params: Query values before URL encoding.
        body: JSON object for a POST, or None for requests without a body.
    """

    path: str
    method: Literal["GET", "POST"] = "GET"
    params: dict[str, str] = field(default_factory=dict)
    body: dict[str, Any] | None = None


class AsyncBackend:
    """Build requests using a shared configuration and an owned or borrowed pool."""

    def __init__(self, settings: Settings, http_client: httpx2.AsyncClient | None) -> None:
        """Use the supplied HTTP client or create a pool for this backend.

        Args:
            settings: Validated configuration shared across requests.
            http_client: Caller-owned HTTP client, or None to create one.

        Raises:
            ConfigurationError: The supplied client has the wrong execution mode.
        """
        if http_client is not None and not isinstance(http_client, httpx2.AsyncClient):
            raise ConfigurationError(f"Expected httpx2.{httpx2.AsyncClient.__name__}")
        self._settings = settings
        self._owned = http_client is None
        self._closed = False
        self._http = httpx2.AsyncClient() if http_client is None else http_client

    def ensure_open(self) -> None:
        """Check that the SDK and the underlying pool are available.

        Raises:
            ConfigurationError: Either the SDK or the HTTP client has closed.
        """
        if self._closed or self._http.is_closed:
            raise ConfigurationError("Client is closed")

    def _build_url(self, path: str) -> str:
        """Append an endpoint to the API root while preserving its path prefix."""
        return f"{self._settings.base_url.rstrip('/')}/{path.lstrip('/')}"

    def _build_headers(self) -> dict[str, str]:
        """Build request headers without changing the HTTP client defaults."""
        return {
            "Authorization": f"Token {self._settings.api_token}",
            "Accept": "application/json",
        }

    def _build_request(self, operation: Request) -> httpx2.Request:
        """Build a fresh HTTP request for one attempt.

        Args:
            operation: Validated path, query parameters and optional JSON body.

        Returns:
            An unsent request using the configured token and timeout.
        """
        return self._http.build_request(
            method=operation.method,
            url=self._build_url(operation.path),
            params=operation.params,
            json=operation.body,
            headers=self._build_headers(),
            timeout=self._settings.timeout,
        )

    async def send(self, operation: Request, response_type: type[T]) -> T:
        """Send an operation and decode its final response.

        Args:
            operation: Request prepared by a resource.
            response_type: Concrete response model for the operation.

        Returns:
            The decoded result with metadata from the final attempt.

        Raises:
            ConfigurationError: The client has closed.
            TransportError: The request failed or timed out after eligible retries.
            APIError: The service returned an unexpected HTTP status.
            ResponseValidationError: The response payload failed validation.
        """
        cfg = self._settings
        attempt = 0
        while True:
            self.ensure_open()
            try:
                request = self._build_request(operation)
                response = await self._http.send(
                    request, stream=True, follow_redirects=False, auth=None
                )
                async with aclosing(response):
                    # Capture header arrival before the body transfer adds latency.
                    received_at = datetime.now(UTC)
                    await response.aread()
            except httpx2.HTTPError as exc:
                delay = retry_delay(operation.method, attempt, cfg.max_retries, exc)
                if delay is None:
                    raise transport_error(exc) from exc
            else:
                delay = retry_delay(operation.method, attempt, cfg.max_retries, response)
                if delay is None:
                    return decode(operation, response, response_type, received_at)
            attempt += 1
            await asyncio.sleep(delay)

    async def aclose(self) -> None:
        """Mark the backend closed and release the pool only if the SDK owns it."""
        if not self._closed and self._owned:
            await self._http.aclose()
        self._closed = True


def _quota(response: httpx2.Response) -> RateLimit:
    """Read monthly quota headers independently, preserving valid zero counts."""

    def count(key: str) -> int | None:
        """Return None for a missing, malformed or negative count."""
        try:
            value = int(response.headers.get("X-RateLimit-" + key, ""))
        except ValueError:
            return None
        return value if value >= 0 else None

    return RateLimit(limit=count("Limit"), used=count("Used"), remaining=count("Remaining"))


def decode(
    op: Request, response: httpx2.Response, response_type: type[T], received_at: datetime
) -> T:
    """Translate the final HTTP response into the requested domain response.

    Args:
        op: Operation used to identify the request in error messages.
        response: HTTP response with its body already read.
        response_type: Concrete model that defines the payload type.
        received_at: UTC timestamp captured when the headers arrived.

    Returns:
        A validated payload with its receipt time and quota snapshot.

    Raises:
        APIError: The HTTP status was unexpected. Statuses 401, 402 and 429
            raise specialized subclasses.
        ResponseValidationError: The body is invalid JSON or does not match
            the expected response model.
    """
    status = response.status_code
    quota = _quota(response)
    label = f"{op.method} /{op.path}"
    if status != 200:
        error: type[APIError] = {
            401: AuthenticationError,
            402: SubscriptionRequiredError,
            429: RateLimitError,
        }.get(status, APIError)
        raise error(label, status, quota)
    try:
        # Converting through float first would round high-precision network and price data.
        data = json.loads(response.content, parse_float=Decimal)
        return response_type.model_validate(
            {
                "data": data,
                "received_at": received_at,
                "rate_limit": quota,
            }
        )
    except (ValueError, InvalidOperation, RecursionError):
        raise ResponseValidationError(f"Invalid response for {label}") from None


def transport_error(exc: httpx2.HTTPError) -> TransportError:
    """Map an HTTP failure to a timeout or general transport error.

    Args:
        exc: HTTP exception from the final attempt.

    Returns:
        An SDK exception suitable for raising with the original cause.
    """
    if isinstance(exc, httpx2.TimeoutException):
        return TimeoutError("WhatToMine request timed out")
    return TransportError("WhatToMine HTTP request failed")
