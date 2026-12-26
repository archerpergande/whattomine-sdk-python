"""Request builders and client methods for mining algorithms."""

from ..._types.algorithms import AlgorithmsResponse
from ..backend import AsyncBackend, Request


class AsyncAlgorithms:
    """Asynchronous access to mining algorithms through client.algorithms."""

    def __init__(self, backend: AsyncBackend):
        """Bind this resource to the client's connection pool.

        Args:
            backend: Transport shared by all resources on this client.
        """
        self._backend = backend

    async def list(self) -> AlgorithmsResponse:
        """List supported mining algorithms.

        Returns:
            Algorithm names and the identifiers accepted by calculations.

        Raises:
            APIError: The service returned an unexpected HTTP status.
            TransportError: The HTTP request failed or timed out.
            ResponseValidationError: The payload or required quota headers are invalid.
        """
        return await self._backend.send(Request("algorithms"), AlgorithmsResponse)
