# Configure a client

Use one [client](../reference/clients.md) for a batch of requests so it can
reuse connections. An async client should stay on the event loop where you
opened it.

## Set timeouts and retries

Here is how to allow one retry and raise the timeout to 15 seconds.

=== "Sync"

    ```python
    from unofficial_whattomine import WhatToMine

    with WhatToMine(timeout=15, max_retries=1) as client:
        gpus = client.gpus.list()
        asics = client.asics.list()
        print(len(gpus.data), len(asics.data))
    ```

=== "Async"

    ```python
    import asyncio

    from unofficial_whattomine import AsyncWhatToMine


    async def main() -> None:
        async with AsyncWhatToMine(timeout=15, max_retries=1) as client:
            gpus, asics = await asyncio.gather(
                client.gpus.list(), client.asics.list()
            )
            print(len(gpus.data), len(asics.data))


    asyncio.run(main())
    ```

The default timeout is 10 seconds per HTTP phase on each attempt. A call
with retries can take longer than the configured timeout.

The default `max_retries=0` keeps retries off. Values from 1 to 3 allow
additional GET attempts on connection errors, connect or read timeouts, and
HTTP 502, 503 or 504. Delays include jitter. If the service asks for a wait
longer than 10 seconds, the client stops retrying. POST requests and HTTP 429
are never retried.

## Supply an HTTP client

Pass an `httpx2.Client` to `WhatToMine`, or an `httpx2.AsyncClient` to
`AsyncWhatToMine`, to share an existing pool. Your application closes the
supplied transport after all users have finished with it.

```python
import httpx2
from unofficial_whattomine import WhatToMine

with httpx2.Client() as http:
    with WhatToMine(http_client=http) as client:
        print(len(client.coins.list().data))
    # The pool remains open here until the outer block exits.
```

When managing the SDK lifecycle manually, call `client.close()` or
`await client.aclose()` during cleanup.

!!! warning "Custom endpoints"
    The default API root is `https://whattomine.com/api/v1`. A `base_url`
    override replaces the entire root, including its path. Only use trusted
    endpoints because they receive your token. Use a dummy token with mocks.
