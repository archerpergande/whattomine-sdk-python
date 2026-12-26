import asyncio
from collections.abc import AsyncIterator

import httpx2
import pytest

from tests.unit.support import quota_headers
from unofficial_whattomine import AsyncWhatToMine


async def test_async_out_of_order_responses() -> None:
    started = asyncio.Event()
    release = asyncio.Event()

    async def handler(request: httpx2.Request) -> httpx2.Response:
        if request.url.path.endswith("/coins"):
            started.set()
            await release.wait()
            used = 1
        else:
            used = 2
        return httpx2.Response(200, json=[], headers=quota_headers(used))

    async with (
        httpx2.AsyncClient(transport=httpx2.MockTransport(handler)) as http,
        AsyncWhatToMine(api_token="test", http_client=http) as client,
        asyncio.timeout(5),
        asyncio.TaskGroup() as group,
    ):
        first = group.create_task(client.coins.list())
        await started.wait()
        second = await client.algorithms.list()
        release.set()
    assert first.result().rate_limit.used == 1
    assert second.rate_limit.used == 2


async def test_async_cancellation_closes_stream() -> None:
    started = asyncio.Event()
    closed = asyncio.Event()

    class BlockedStream(httpx2.AsyncByteStream):
        async def __aiter__(self) -> AsyncIterator[bytes]:
            started.set()
            await asyncio.Event().wait()
            yield b"[]"

        async def aclose(self) -> None:
            closed.set()

    def handler(request: httpx2.Request) -> httpx2.Response:
        return httpx2.Response(200, stream=BlockedStream())

    async with (
        httpx2.AsyncClient(transport=httpx2.MockTransport(handler)) as http,
        AsyncWhatToMine(api_token="test", http_client=http) as client,
        asyncio.timeout(5),
        asyncio.TaskGroup() as group,
    ):
        task = group.create_task(client.coins.list())
        await started.wait()
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
        assert closed.is_set()
        assert not http.is_closed
