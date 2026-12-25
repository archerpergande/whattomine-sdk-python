# Generated from src/unofficial_whattomine/_async/resources/nicehash.py. Do not edit directly.
"""Request builders and client methods for NiceHash statistics."""

from datetime import date

from ..._common.params import date_params, validate_id
from ..._types.nicehash import NiceHashStatsHistoryResponse
from ..backend import Backend, Request


class NiceHash:
    """Synchronous access to NiceHash statistics through client.nicehash."""

    def __init__(self, backend: Backend):
        """Bind this resource to the client's connection pool.

        Args:
            backend: Transport shared by all resources on this client.
        """
        self._backend = backend

    def stats_history(
        self, nicehash_id: int, *, start_date: date | None = None, end_date: date | None = None
    ) -> NiceHashStatsHistoryResponse:
        """Fetch daily NiceHash speed and price on a Business plan.

        The service clamps the requested dates to the available interval.

        Args:
            nicehash_id: ID of a calculation result tagged NICEHASH.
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
            f"nicehash/{validate_id(nicehash_id)}/stats_history",
            params=date_params(start_date, end_date),
        )
        return self._backend.send(
            operation,
            NiceHashStatsHistoryResponse,
        )
