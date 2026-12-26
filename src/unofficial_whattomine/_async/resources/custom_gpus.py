"""Request builders and client methods for custom GPUs."""

from ..._types.custom_gpus import CustomGPUsResponse
from ..backend import AsyncBackend, Request


class AsyncCustomGPUs:
    """Asynchronous access to custom GPUs through client.custom_gpus."""

    def __init__(self, backend: AsyncBackend):
        """Bind this resource to the client's connection pool.

        Args:
            backend: Transport shared by all resources on this client.
        """
        self._backend = backend

    async def list(self) -> CustomGPUsResponse:
        """List the account owner's custom GPUs.

        Returns:
            Saved GPUs with configured hashrates. Custom IDs cannot be used for
            stock GPU history.

        Raises:
            APIError: The service returned an unexpected HTTP status.
            TransportError: The HTTP request failed or timed out.
            ResponseValidationError: The payload or required quota headers are invalid.
        """
        return await self._backend.send(Request("custom_gpus"), CustomGPUsResponse)
