# Unofficial WhatToMine Python Client

Compare mining profitability, browse GPUs and ASICs, and retrieve historical
data from the [WhatToMine v1 API](https://whattomine.com/api-docs). The
synchronous and asynchronous clients return the same typed Python models.

[Documentation](https://archerpergande.github.io/whattomine-sdk-python/) |
[API reference](https://whattomine.com/api-docs) |
[Changelog](https://github.com/archerpergande/whattomine-sdk-python/blob/main/CHANGELOG.md)

This independent project is unaffiliated with WhatToMine. All trademarks
belong to their respective owners.

## Install

You'll need **Python 3.11 or newer** and a **WhatToMine API token**.

```sh
python -m pip install unofficial-whattomine
```

If you use uv, run `uv add unofficial-whattomine`. The package name uses a
hyphen and the Python import uses an underscore. All 1.x releases target API v1.

## Make your first request

[Set `WHATTOMINE_API_TOKEN` in your shell](https://archerpergande.github.io/whattomine-sdk-python/quickstart/#authentication).
Both clients read it automatically. You can also pass a token from a secret
manager using `api_token=`. Keep your token out of source code.

This example uses one API request to list available algorithms. It prints
the first five names, their calculation identifiers and your remaining quota.

```python
from unofficial_whattomine import WhatToMine

with WhatToMine() as client:
    response = client.algorithms.list()

for algorithm in response.data[:5]:
    print(algorithm.name, algorithm.param_name)

print(response.rate_limit.remaining, "requests left this month")
```

Every successful response includes `.data` for the result, `.rate_limit` for
the monthly quota at the time of the request and `.received_at` for the UTC
receipt time.

## Compare profitability

Use the algorithm's `param_name` as the calculation identifier. This example
ranks estimated 24-hour profits for a SHA-256 miner drawing 3,500 watts at
110 TH/s, with electricity at $0.10 per kWh and a 0.5% pool fee.

```python
from unofficial_whattomine import AlgorithmSetting, CalculationRequest, WhatToMine

request = CalculationRequest(
    settings=[
        AlgorithmSetting(
            algorithm="sha256",
            power=3500,
            hashrate=110_000_000_000_000,  # hashes per second
        )
    ],
    cost=0.10,
    fee=0.5,
)

with WhatToMine() as client:
    results = client.calculations.calculate(request=request).data

for row in sorted(results, key=lambda item: item.profit24, reverse=True):
    print(row.tag, row.profit24)
```

Profit and revenue use `Decimal` to preserve precision. The
[profitability guide](https://archerpergande.github.io/whattomine-sdk-python/guides/profitability/)
covers per-algorithm fees and shorthand inputs such as `3500|110T`.

## Use asyncio

Reuse a client across calls to share connections. The async client works with
asyncio and should stay on one event loop.

```python
import asyncio

from unofficial_whattomine import AsyncWhatToMine


async def main() -> None:
    async with AsyncWhatToMine() as client:
        gpus, asics = await asyncio.gather(client.gpus.list(), client.asics.list())
        print(len(gpus.data), "GPUs and", len(asics.data), "ASICs")


asyncio.run(main())
```

Use the same resource methods with either client. The example above sends
two requests, each with its own quota snapshot.

## Explore the API

| Task | Methods | Minimum plan |
| --- | --- | --- |
| Browse algorithms and coins | `algorithms.list()`, `coins.list()` | Free |
| Browse hardware | `gpus.list()`, `asics.list()` | Free |
| Read your saved hardware | `custom_gpus.list()`, `custom_asics.list()` | Free |
| Estimate profitability | `calculations.calculate(request=...)`, `calculations.calculate_query(settings=...)` | Free |
| Get daily hardware revenue | `gpus.history(gpu_id)`, `asics.history(asic_id)` | Pro |
| Get network or NiceHash statistics | `coins.stats_history(coin_id)`, `nicehash.stats_history(nicehash_id)` | Business |

The [history guide](https://archerpergande.github.io/whattomine-sdk-python/guides/history/)
shows how to find IDs, filter by coin and select a date range.

## Handle errors

Import exceptions from `unofficial_whattomine.exceptions`. Catch specific
errors before `APIError` when you need to handle a particular HTTP status.

```python
from unofficial_whattomine import WhatToMine
from unofficial_whattomine.exceptions import APIError, RateLimitExceededError

with WhatToMine() as client:
    try:
        response = client.coins.list()
    except RateLimitExceededError as exc:
        print("Monthly quota exhausted", exc.rate_limit.limit)
    except APIError as exc:
        print(exc.operation, exc.status_code)
    else:
        print(len(response.data), "coins")
        print(response.rate_limit.remaining, "calls left")
```

Catch `WhatToMineError` for all SDK errors. See the
[quota and error guide](https://archerpergande.github.io/whattomine-sdk-python/guides/errors/)
for authentication failures, subscription restrictions and invalid responses.

Both clients default to a 10-second timeout per HTTP phase and zero retries.
The [configuration guide](https://archerpergande.github.io/whattomine-sdk-python/guides/configuration/)
explains how to adjust timeouts and enable retries for transient GET failures.

## Project information

- [Contributing](https://github.com/archerpergande/whattomine-sdk-python/blob/main/CONTRIBUTING.md)
- [Reporting security issues](https://github.com/archerpergande/whattomine-sdk-python/blob/main/SECURITY.md)
- [MIT license](https://github.com/archerpergande/whattomine-sdk-python/blob/main/LICENSE)
