# Generated from src/unofficial_whattomine/_async/client.py. Do not edit directly.
"""Synchronous access to the WhatToMine v1 API."""

from types import TracebackType
from typing import Self

import httpx2

from .._common.settings import DEFAULT_MAX_RETRIES, DEFAULT_TIMEOUT, DEFAULT_URL, create_settings
from .backend import Backend
from .resources.algorithms import Algorithms
from .resources.asics import ASICs
from .resources.calculations import Calculations
from .resources.coins import Coins
from .resources.custom_asics import CustomASICs
from .resources.custom_gpus import CustomGPUs
from .resources.gpus import GPUs
from .resources.nicehash import NiceHash


class WhatToMine:
    """Synchronous client for the WhatToMine v1 API.

    Reuse the client across requests to share connections.
    Use a sync context manager or call client.close() when finished.
    Each operation returns a typed response.

    Attributes:
        algorithms: Supported algorithms and their calculation identifiers.
        asics: Stock ASIC miners and daily revenue history.
        calculations: Profitability estimates from structured or shorthand inputs.
        coins: Active coins, exchange prices and network history.
        custom_asics: ASIC configurations saved in the token owner's account.
        custom_gpus: GPU configurations saved in the token owner's account.
        gpus: Stock GPUs and daily revenue history.
        nicehash: Historical speed and price for NiceHash entries.

    Example:
        With WHATTOMINE_API_TOKEN set:

        ```python
        from unofficial_whattomine import WhatToMine

        with WhatToMine() as client:
            response = client.algorithms.list()
            for algorithm in response.data:
                print(algorithm.name, algorithm.param_name)
        ```
    """

    def __init__(
        self,
        *,
        api_token: str | None = None,
        base_url: str = DEFAULT_URL,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        http_client: httpx2.Client | None = None,
    ) -> None:
        """Configure the client and its resources without making a request.

        Args:
            api_token: API token. If omitted, read WHATTOMINE_API_TOKEN.
            base_url: Complete API root including any path prefix. Only supply
                a trusted URL because requests include the token.
            timeout: Positive timeout in seconds per HTTP phase per attempt.
                Defaults to 10 seconds.
            max_retries: Extra attempts for transient GET failures, from 0 to 3.
                Defaults to 0. POST requests and HTTP 429 are never retried.
            http_client: Optional httpx2.Client managed by the caller.
                Closing the SDK leaves this client open.

        Raises:
            ConfigurationError: The token is missing or malformed, the timeout
                or retry count is invalid, or the HTTP client type is incorrect.
        """
        settings = create_settings(
            api_token=api_token,
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
        )
        self._backend = Backend(settings, http_client)
        self.algorithms = Algorithms(self._backend)
        self.asics = ASICs(self._backend)
        self.calculations = Calculations(self._backend)
        self.coins = Coins(self._backend)
        self.custom_asics = CustomASICs(self._backend)
        self.custom_gpus = CustomGPUs(self._backend)
        self.gpus = GPUs(self._backend)
        self.nicehash = NiceHash(self._backend)

    def close(self) -> None:
        """Close the SDK and release its own pool. Repeated calls are safe."""
        self._backend.close()

    def __enter__(self) -> Self:
        """Return the open client for use in a sync context manager.

        Raises:
            ConfigurationError: The SDK or its HTTP client is closed.
        """
        self._backend.ensure_open()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        """Close the client and propagate any exception from the context."""
        self.close()
