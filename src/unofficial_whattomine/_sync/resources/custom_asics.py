# Generated from src/unofficial_whattomine/_async/resources/custom_asics.py. Do not edit directly.
"""Request builders and client methods for custom ASICs."""

from ..._types.custom_asics import CustomASICsResponse
from ..backend import Backend, Request


class CustomASICs:
    """Synchronous access to custom ASICs through client.custom_asics."""

    def __init__(self, backend: Backend):
        """Bind this resource to the client's connection pool.

        Args:
            backend: Transport shared by all resources on this client.
        """
        self._backend = backend

    def list(self) -> CustomASICsResponse:
        """List the account owner's custom ASICs.

        Returns:
            Saved configurations. Custom IDs cannot be used for stock ASIC history.

        Raises:
            APIError: The service returned an unexpected HTTP status.
            TransportError: The HTTP request failed or timed out.
            ResponseValidationError: The payload or required quota headers are invalid.
        """
        return self._backend.send(Request("custom_asics"), CustomASICsResponse)
