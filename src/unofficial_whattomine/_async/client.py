"""Asynchronous access to the WhatToMine v1 API."""

from types import TracebackType
from typing import Self

import httpx2

from .._common.settings import DEFAULT_MAX_RETRIES, DEFAULT_TIMEOUT, DEFAULT_URL, create_settings
from .backend import AsyncBackend
from .resources.algorithms import AsyncAlgorithms
from .resources.asics import AsyncASICs
from .resources.calculations import AsyncCalculations
from .resources.coins import AsyncCoins
from .resources.custom_asics import AsyncCustomASICs
from .resources.custom_gpus import AsyncCustomGPUs
from .resources.gpus import AsyncGPUs
from .resources.nicehash import AsyncNiceHash


class AsyncWhatToMine:
    """Asynchronous client for the WhatToMine v1 API.

    Reuse the client across requests to share connections.
    Use an async context manager or call await client.aclose() when finished.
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
        With WHATTOMINE_API_TOKEN set, inside an async function:

        ```python
        from unofficial_whattomine import AsyncWhatToMine

        async with AsyncWhatToMine() as client:
            response = await client.algorithms.list()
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
        http_client: httpx2.AsyncClient | None = None,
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
            http_client: Optional httpx2.AsyncClient managed by the caller.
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
        self._backend = AsyncBackend(settings, http_client)
        self.algorithms = AsyncAlgorithms(self._backend)
        self.asics = AsyncASICs(self._backend)
        self.calculations = AsyncCalculations(self._backend)
        self.coins = AsyncCoins(self._backend)
        self.custom_asics = AsyncCustomASICs(self._backend)
        self.custom_gpus = AsyncCustomGPUs(self._backend)
        self.gpus = AsyncGPUs(self._backend)
        self.nicehash = AsyncNiceHash(self._backend)

    async def aclose(self) -> None:
        """Close the SDK and release its own pool. Repeated calls are safe."""
        await self._backend.aclose()

    async def __aenter__(self) -> Self:
        """Return the open client for use in an async context manager.

        Raises:
            ConfigurationError: The SDK or its HTTP client is closed.
        """
        self._backend.ensure_open()
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        """Close the client and propagate any exception from the context."""
        await self.aclose()
