# Generated from src/unofficial_whattomine/_async/resources/calculations.py. Do not edit directly.
"""Synchronous profitability calculations."""

from collections.abc import Mapping

from pydantic import ValidationError

from ..._types.calculations import CalculationRequest, CalculationResponse, _Query
from ...exceptions import InvalidRequestError
from ..backend import Backend, Request


class Calculations:
    """Synchronous access to profitability calculations through client.calculations."""

    def __init__(self, backend: Backend):
        """Bind this resource to the client's connection pool.

        Args:
            backend: Transport shared by all resources on this client.
        """
        self._backend = backend

    def calculate(self, *, request: CalculationRequest) -> CalculationResponse:
        """Estimate profitability with structured inputs via POST.

        Args:
            request: At least one algorithm setting with power in watts and
                hashrate in hashes per second. An algorithm fee overrides the
                global pool fee. The SDK never retries this POST.

        Returns:
            A response containing estimates for coins and NiceHash entries.

        Raises:
            InvalidRequestError: The supplied settings fail revalidation.
            APIError: The service returned an unexpected HTTP status.
            TransportError: The HTTP request failed or timed out.
            ResponseValidationError: The payload or required quota headers are invalid.
        """
        return self._backend.send(self._build_calculate(request), CalculationResponse)

    def calculate_query(
        self, *, settings: Mapping[str, str], cost: float | None = None, fee: float | None = None
    ) -> CalculationResponse:
        """Estimate profitability using the shorthand GET format.

        Args:
            settings: Map algorithm parameter names to unescaped strings in
                the form "power|hashrateUnit" or "power|hashrateUnit|fee".
                For example, {"lrev2": "1500|145M", "eth": "2000|100G|0.5"}.
            cost: Electricity cost. Omit to leave the service default in effect.
            fee: Global pool fee in percent, from 0 to 100. An algorithm fee
                takes precedence. Without either fee, the coin default applies.

        Returns:
            A response containing the same result types as calculate().

        Raises:
            InvalidRequestError: A key is reserved, a setting has the wrong
                structure, or a numeric option is invalid.
            APIError: The service returned an unexpected HTTP status.
            TransportError: The HTTP request failed or timed out.
            ResponseValidationError: The payload or required quota headers are invalid.
        """
        return self._backend.send(
            self._build_calculate_query(settings, cost, fee), CalculationResponse
        )

    def _build_calculate(self, request: CalculationRequest) -> Request:
        """Revalidate mutable settings and serialize only explicitly supplied fields."""
        try:
            # Keep explicit nulls and zero fees distinct from omitted fields.
            body = CalculationRequest.model_validate(request).model_dump(exclude_unset=True)
        except ValidationError:
            raise InvalidRequestError("Invalid calculation settings") from None
        return Request("calculate", method="POST", body=body)

    def _build_calculate_query(
        self, settings: Mapping[str, str], cost: float | None, fee: float | None
    ) -> Request:
        """Check shorthand fields and merge global options before URL encoding."""
        try:
            query = _Query(settings=dict(settings), cost=cost, fee=fee)
        except (ValueError, TypeError):
            raise InvalidRequestError(
                "Expected shorthand settings, numeric cost and fee (0-100)"
            ) from None
        params = query.settings
        for key, value in params.items():
            if not key.strip() or key.lower() in {"cost", "fee", "api_token"}:
                raise InvalidRequestError("Invalid or reserved algorithm name")
            parts = value.split("|")
            if len(parts) not in (2, 3) or not all(part.strip() for part in parts):
                raise InvalidRequestError("Expected power|hashrateUnit or power|hashrateUnit|fee")
        if query.cost is not None:
            params["cost"] = str(query.cost)
        if query.fee is not None:
            params["fee"] = str(query.fee)
        return Request("calculate", params=params)
