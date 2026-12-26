# Quickstart

You'll need Python 3.11 or newer and a WhatToMine API token.
Client versions in the 1.x series target API v1.

## Install

=== "From PyPI"

    Once version 1.0.0 is published, install the v1 series with pip.

    ```sh
    python -m pip install "unofficial-whattomine>=1,<2"
    ```

=== "From a checkout"

    From the repository root, install the current source in your environment.

    ```sh
    python -m pip install .
    ```

The package name uses a hyphen. Python imports use an underscore.

## Authentication

Set `WHATTOMINE_API_TOKEN` in the environment that runs your script.
For a local session, enter your token at a hidden prompt.

=== "PowerShell 7"

    ```powershell
    $env:WHATTOMINE_API_TOKEN = Read-Host "WhatToMine API token" -MaskInput
    ```

=== "Bash"

    ```bash
    read -rsp "WhatToMine API token: " WHATTOMINE_API_TOKEN
    export WHATTOMINE_API_TOKEN
    ```

Both clients read this variable when you create them. To use a secret manager,
pass the token directly as `api_token=`. An explicit value takes precedence.
Keep tokens out of source files and logs.

## Make your first request

List the algorithms and print each identifier alongside its display name.
Use the identifier when you [calculate profitability](guides/profitability.md).

=== "Sync"

    ```python
    from unofficial_whattomine import WhatToMine

    with WhatToMine() as client:
        response = client.algorithms.list()
        for algorithm in response.data:
            print(algorithm.param_name, algorithm.name)
        print(response.rate_limit.remaining, "calls left")
    ```

=== "Async"

    ```python
    import asyncio

    from unofficial_whattomine import AsyncWhatToMine


    async def main() -> None:
        async with AsyncWhatToMine() as client:
            response = await client.algorithms.list()
            for algorithm in response.data:
                print(algorithm.param_name, algorithm.name)
            print(response.rate_limit.remaining, "calls left")


    asyncio.run(main())
    ```

## Read a result

| Attribute | What it tells you |
| --- | --- |
| `response.data` | The operation's typed result. For this call it is a list of algorithms. |
| `response.received_at` | When the client received the headers, in UTC. |
| `response.rate_limit.remaining` | How many requests were left when the service answered. |

The context manager closes the client when the block exits. Reuse one open
client for multiple calls. **Resource examples** assume you are inside the
corresponding `with` or `async with` block above.

If client creation fails, check the environment variable. If the service
rejects a request, see [handling errors](guides/errors.md).
