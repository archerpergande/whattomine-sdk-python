# Generated from src/unofficial_whattomine/_async/resources/coins.py. Do not edit directly.
"""Request builders and client methods for coins."""

from datetime import date

from ..._common.params import date_params, validate_id
from ..._types.coins import CoinsResponse, CoinStatsHistoryResponse
from ..backend import Backend, Request


class Coins:
    """Synchronous access to coins through client.coins."""

    def __init__(self, backend: Backend):
        """Bind this resource to the client's connection pool.

        Args:
            backend: Transport shared by all resources on this client.
        """
        self._backend = backend

    def list(self) -> CoinsResponse:
        """List active coins.

        Returns:
            Network statistics, default fees and exchange quotes for active coins.

        Raises:
            APIError: The service returned an unexpected HTTP status.
            TransportError: The HTTP request failed or timed out.
            ResponseValidationError: The payload or required quota headers are invalid.
        """
        return self._backend.send(Request("coins"), CoinsResponse)

    def stats_history(
        self, coin_id: int, *, start_date: date | None = None, end_date: date | None = None
    ) -> CoinStatsHistoryResponse:
        """Fetch daily difficulty and network hashrate on a Business plan.

        The service clamps the requested dates to the available interval.

        Args:
            coin_id: ID of an active coin from client.coins.list().
            start_date: First requested day. The service defaults to 30 days ago.
            end_date: Last requested day. The service defaults to yesterday.

        Returns:
            A response whose data contains the available dates, the effective
            range and the daily observations in the history object's data field.

        Raises:
            InvalidRequestError: The ID or a date has the wrong type.
            SubscriptionRequiredError: The service requires Business access.
            APIError: The service returned an unexpected HTTP status.
            TransportError: The HTTP request failed or timed out.
            ResponseValidationError: The payload or required quota headers are invalid.
        """
        operation = Request(
            f"coins/{validate_id(coin_id)}/stats_history", params=date_params(start_date, end_date)
        )
        return self._backend.send(operation, CoinStatsHistoryResponse)
