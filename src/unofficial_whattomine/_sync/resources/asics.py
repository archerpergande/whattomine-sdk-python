# Generated from src/unofficial_whattomine/_async/resources/asics.py. Do not edit directly.
"""Request builders and client methods for stock ASICs."""

from ..._common.params import history_params, validate_id
from ..._types.asics import ASICsResponse
from ..._types.history import RevenueHistoryResponse
from ..backend import Backend, Request


class ASICs:
    """Synchronous access to stock ASICs through client.asics."""

    def __init__(self, backend: Backend):
        """Bind this resource to the client's connection pool.

        Args:
            backend: Transport shared by all resources on this client.
        """
        self._backend = backend

    def list(self) -> ASICsResponse:
        """List available stock ASIC miners.

        Returns:
            Active miners and their algorithm performance. Use the ID to distinguish
            variants that share a manufacturer and model.

        Raises:
            APIError: The service returned an unexpected HTTP status.
            TransportError: The HTTP request failed or timed out.
            ResponseValidationError: The payload or required quota headers are invalid.
        """
        return self._backend.send(Request("asics"), ASICsResponse)

    def history(self, asic_id: int, *, coin_tag: str | None = None) -> RevenueHistoryResponse:
        """Fetch daily revenue for a stock ASIC on a paid plan.

        Args:
            asic_id: Stock ID from client.asics.list(). Custom IDs are separate.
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
        operation = Request(
            f"asics/{validate_id(asic_id)}/history", params=history_params(coin_tag)
        )
        return self._backend.send(operation, RevenueHistoryResponse)
