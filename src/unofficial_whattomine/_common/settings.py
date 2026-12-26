"""Resolve credentials and validate settings before allocating a pool."""

import math
import os
from dataclasses import dataclass, field

from ..exceptions import ConfigurationError

DEFAULT_URL = "https://whattomine.com/api/v1"
DEFAULT_TIMEOUT = 10.0
DEFAULT_MAX_RETRIES = 0


@dataclass
class Settings:
    """Configuration shared by the resources on a client.

    Attributes:
        api_token: Resolved WhatToMine token, excluded from the object repr.
        base_url: Trusted API root including any required path prefix.
        timeout: Timeout in seconds for each HTTP phase.
        max_retries: Maximum extra attempts for eligible GET failures.
    """

    api_token: str = field(repr=False)
    base_url: str
    timeout: float
    max_retries: int


def create_settings(
    api_token: str | None = None,
    base_url: str = DEFAULT_URL,
    timeout: float = DEFAULT_TIMEOUT,
    max_retries: int = DEFAULT_MAX_RETRIES,
) -> Settings:
    """Resolve client options and validate them before opening connections.

    Args:
        api_token: Explicit token, or None to read WHATTOMINE_API_TOKEN.
        base_url: Caller-supplied API root. The caller must trust this URL.
        timeout: Positive, finite timeout in seconds per phase.
        max_retries: Number of additional GET attempts, from 0 to 3.

    Returns:
        Settings with the resolved API token.

    Raises:
        ConfigurationError: The token, timeout or retry count is invalid.
    """
    token = os.getenv("WHATTOMINE_API_TOKEN", "") if api_token is None else api_token
    if (
        not isinstance(token, str)
        or not token
        or not token.isascii()
        or not token.isprintable()
        or any(c.isspace() for c in token)
    ):
        raise ConfigurationError("Set api_token or WHATTOMINE_API_TOKEN to a valid token")

    if type(timeout) not in (int, float) or not math.isfinite(timeout) or timeout <= 0:
        raise ConfigurationError("timeout must be a positive number of seconds")

    if type(max_retries) is not int or not 0 <= max_retries <= 3:
        raise ConfigurationError("max_retries must be an integer from 0 to 3")

    return Settings(
        api_token=token,
        base_url=base_url,
        timeout=timeout,
        max_retries=max_retries,
    )
