# Generated from src/unofficial_whattomine/_async/resources/gpus.py. Do not edit directly.
"""Request builders and client methods for stock GPUs."""

from ..._common.params import history_params, validate_id
from ..._types.gpus import GPUsResponse
from ..._types.history import RevenueHistoryResponse
from ..backend import Backend, Request


class GPUs:
    """Synchronous access to stock GPUs through client.gpus."""

    def __init__(self, backend: Backend):
        """Bind this resource to the client's connection pool.

        Args:
            backend: Transport shared by all resources on this client.
        """
        self._backend = backend

    def list(self) -> GPUsResponse:
        """List available stock GPUs.

        Returns:
            Stock GPU identifiers and performance figures for each algorithm.

        Raises:
            APIError: The service returned an unexpected HTTP status.
            TransportError: The HTTP request failed or timed out.
            ResponseValidationError: The payload or required quota headers are invalid.
        """
        return self._backend.send(Request("gpus"), GPUsResponse)

    def history(self, gpu_id: int, *, coin_tag: str | None = None) -> RevenueHistoryResponse:
        """Fetch daily revenue for a stock GPU on a paid plan.

        Args:
            gpu_id: Stock ID from client.gpus.list(). Custom IDs are separate.
            coin_tag: Coin ticker to follow. Omit to let WhatToMine select the
                highest revenue coin independently for each day.

        Returns:
            A response whose data lists the selected coin and daily revenue
            in BTC and USD for each observation.

        Raises:
            InvalidRequestError: The ID is not an integer or the ticker is not a string.
            APIError: The service returned an unexpected HTTP status.
            TransportError: The HTTP request failed or timed out.
            ResponseValidationError: The payload or required quota headers are invalid.
        """
        operation = Request(f"gpus/{validate_id(gpu_id)}/history", params=history_params(coin_tag))
        return self._backend.send(operation, RevenueHistoryResponse)
