# Unofficial WhatToMine Python Client

An unofficial Python 3.11+ client for the [WhatToMine v1 API](https://whattomine.com/api-docs).
Discover hardware, compare mining profitability, and fetch historical data with
synchronous or asynchronous calls. Both clients use the same typed Pydantic models.

This project is independently maintained. WhatToMine does not sponsor, endorse,
or maintain it. All trademarks belong to their respective owners.

## Install

Install the published package with pip.

```sh
python -m pip install unofficial-whattomine
```

For an unreleased checkout, run `python -m pip install .` from the repository root.
The distribution name is `unofficial-whattomine`. Import it as `unofficial_whattomine`.
The API contract submodule is optional for installation and normal use.

## API compatibility

The package major version follows the WhatToMine API major version.
All `1.x.x` releases target API v1. To stay on v1, install
`python -m pip install "unofficial-whattomine>=1,<2"`.

## First request

Set `WHATTOMINE_API_TOKEN` in your environment or pass `api_token=` to either
constructor. An explicit token takes precedence. The SDK sends the token in
the Authorization header. Keep it out of source control.

```python
from unofficial_whattomine import WhatToMine

with WhatToMine() as client:
    for algorithm in client.algorithms.list().data:
        print(algorithm.name, algorithm.param_name)
```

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

## Compare profitability

Use an algorithm's `param_name`, power in watts, and hashrate in hashes per second.
Fees are percentages. A per-algorithm fee overrides the global fee.

```python
from unofficial_whattomine import AlgorithmSetting, CalculationRequest, WhatToMine

request = CalculationRequest(
    settings=[
        AlgorithmSetting(
            algorithm="sha256", power=3500, hashrate=110_000_000_000_000, fee=0.5
        )
    ],
    cost=0.10,
    fee=1,
)

with WhatToMine() as client:
    results = client.calculations.calculate(request=request).data
    for coin in sorted(results, key=lambda row: row.profit24, reverse=True):
        print(coin.tag, coin.profit24)
```

The structured call sends JSON via POST. Leaving an optional field unset omits it.
Passing `None` explicitly sends JSON null for nullable fields. Profitability,
revenue, and network metrics use `Decimal` to preserve precision.

For existing shorthand inputs, use GET with `power|hashrateUnit` or
`power|hashrateUnit|fee`. Pass unescaped values so the SDK can encode them once.

```python
from unofficial_whattomine import WhatToMine

with WhatToMine() as client:
    results = client.calculations.calculate_query(
        settings={"lrev2": "1500|145M", "eth": "2000|100G|0.5"},
        cost=0.10,
        fee=1,
    ).data
```

## Response models

Every successful call returns a typed response. Read `.data` for the payload,
`.received_at` for the UTC receipt time and `.rate_limit` for the quota reported
on that request. Concurrent calls retain their own metadata. For HTTP failures,
read `.status_code` on the raised `APIError`.

For example, `client.gpus.list()` returns a `GPUsResponse` whose `.data` is a
list of `GPU` objects. For statistics, `.data` is the complete history object.
Its own `data` field contains the daily records.

```python
from unofficial_whattomine import WhatToMine

with WhatToMine() as client:
    coin = client.coins.list().data[0]
    history = client.coins.stats_history(coin.id).data  # Business plan
    print(history.start_date, history.end_date)
    for day in history.data:
        print(day.date, day.difficulty)
```

### Model imports

Import request, payload and response types directly from the package root.

```python
from unofficial_whattomine import GPU, GPUsResponse, RateLimit, RateLimitedResponse, Response
```

## Catalogs and history

Use the same methods with `await` on `AsyncWhatToMine`. Each list call returns
the full array in one request.

| Method | `response.data` |
| --- | --- |
| `client.algorithms.list()` | `list[Algorithm]` |
| `client.coins.list()` | `list[Coin]` |
| `client.gpus.list()` | `list[GPU]` |
| `client.asics.list()` | `list[ASIC]` |
| `client.custom_gpus.list()` | `list[CustomGPU]` |
| `client.custom_asics.list()` | `list[CustomASIC]` |
| `client.gpus.history(gpu_id, coin_tag=None)` | `list[RevenueHistoryEntry]` |
| `client.asics.history(asic_id, coin_tag=None)` | `list[RevenueHistoryEntry]` |
| `client.coins.stats_history(coin_id, start_date=None, end_date=None)` | `CoinStatsHistory` |
| `client.nicehash.stats_history(nicehash_id, start_date=None, end_date=None)` | `NiceHashStatsHistory` |

Hardware history requires a paid plan. Omit `coin_tag` to get the highest-revenue
coin for each day. Statistics history requires a Business subscription. Use an
ID from `coins.list().data` for coin stats or a calculation result tagged `NICEHASH`
for NiceHash stats. Pass either or both bounds as `datetime.date` objects.
The service chooses defaults and can limit the interval to available data.

## Quota and errors

The base `Response` provides `received_at`. All current operations return a
`RateLimitedResponse` subclass with a required `rate_limit` snapshot.
Its `limit`, `used`, and `remaining` fields are nonnegative integers. Zero
remaining means the monthly quota is exhausted.

Only `RateLimitExceededError` carries a quota snapshot among HTTP exceptions.
Missing or invalid quota headers on a rate-limited success or an HTTP 429
raise `ResponseValidationError`. For a malformed 429, its `__cause__` is
an `APIError` with status 429.

```python
from unofficial_whattomine import WhatToMine
from unofficial_whattomine.exceptions import APIError, RateLimitExceededError

with WhatToMine(timeout=15, max_retries=1) as client:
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

Import exceptions from `unofficial_whattomine.exceptions`.
Catch `WhatToMineError` for SDK failures. `APIError` covers HTTP errors including
`AuthenticationError` (401), `SubscriptionRequiredError` (402), and
`RateLimitExceededError` (429). `TransportError` includes `unofficial_whattomine.exceptions.TimeoutError`.
`ResponseValidationError` indicates an invalid payload or invalid required quota headers.
Client setup and invalid method arguments can raise `ConfigurationError` and
`InvalidRequestError`. Constructing invalid request models raises
`pydantic.ValidationError`.

## Configuration

- `timeout` defaults to 10 seconds per HTTP phase per attempt.
- `max_retries` defaults to zero. Set it to 1Ã¢â‚¬â€œ3 for transient GET failures
  (connection errors, connect/read timeouts, HTTP 502/503/504). Retries use
  jittered backoff and respect Retry-After, giving up for waits over 10 seconds.
  POST and monthly quota errors are never retried by the SDK.
- `base_url` defaults to `https://whattomine.com/api/v1`. Overrides must include
  the full API root. Only use trusted destinations since they receive the token.
  Redirects are disabled.
- `http_client` accepts an `httpx2.Client` or `httpx2.AsyncClient` matching the SDK
  client. You own and close injected clients. Without a context manager call
  `client.close()` or `await client.aclose()` to release SDK-owned resources.

## Development

Edit the client, backend and resource methods in `src/unofficial_whattomine/_async/`.
The [generator](https://github.com/archerpergande/whattomine-sdk-python/blob/main/tools/generate_sync.py)
produces the entire `_sync/` tree. Both clients share the types in `_types/`,
the helpers in `_common/` and the public exceptions. Generation is only needed
when developing the SDK. Include generated changes with their source changes.

Regenerate from the repository root, then check for drift without writing files.

```sh
uv run --locked --group codegen python tools/generate_sync.py
uv run --locked --group codegen python tools/generate_sync.py --check
```

If a source module was deleted or renamed, review and remove its reported
orphan in `_sync/`. CI checks generation with Python 3.14.

```sh
uv sync --locked --group test
uv run --locked --group test pytest tests/unit --cov
uv run ruff check src tools tests
uv run ruff format --check src tools tests
uv run --locked --group test mypy src tests
uv build
```

### Unit tests

Write equivalent client tests in `tests/unit/_async/` as top-level functions
named `test_async_<behavior>`. The same generator produces `test_<behavior>`
in `tests/unit/_sync/`. For example, `test_async_list_coins` becomes
`test_list_coins`. Run either directory directly with pytest during development.

Keep shared validation tests, public API checks and async-only behavior such
as cancellation outside both trees. Tests use local payloads and
`httpx2.MockTransport` and require no credentials, API submodule or Docker.

### Integration tests

Pytest runs unit tests by default. To exercise both clients over HTTP against
the [pinned API mock](https://github.com/archerpergande/whattomine-api/tree/c220df362361cbfe5c713a77bb37efeea3f51a61),
start Docker and run these commands from the repository root.

```sh
git submodule update --init --recursive
uv run --locked python tools/mock_server.py start
uv run --locked python tools/mock_server.py status
uv run --locked --group test pytest tests/integration
uv run --locked python tools/mock_server.py stop
```

The helper uses the Compose project `unofficial-whattomine-integration` with strict
validation and optional stubs. It waits for readiness and writes
`WHATTOMINE_MOCK_URL=http://127.0.0.1:14012` to the ignored `.env.test`.
Use `start --port 14013` to choose another port. The stop command removes
the generated file. A process-level `WHATTOMINE_MOCK_URL` takes precedence
and can point to an existing dedicated mock at its origin without a path.
Pytest checks `/_mock/health` and exits with an error if the server is unavailable.

Run tests serially against a dedicated mock. Write mirrored cases under
`tests/integration/_async/` and regenerate with the same command as unit tests.
Use the `mock_server` fixture to register one-use responses for specific requests.
Each test cleans up only its own registrations.

The suite exercises all 12 operations. Strict validation in v1.0.0 rejects
dynamic algorithm keys on `GET /calculate` with HTTP 400. Integration tests
cover the declared `cost` and `fee` parameters and structured POST bodies.
Unit tests verify dynamic key serialization. The live suite exercises these
keys against WhatToMine.

### Live smoke tests

The async live suite runs manually, outside CI and the default pytest run.
**Live requests consume your monthly API quota.** Preview the selected
operations and maximum request count with `--collect-only`. This requires
no token and sends no API requests.

```sh
uv run --locked --group test pytest tests/live --tier business --collect-only
```

| Tier | Coverage | Maximum requests per full run |
| --- | --- | ---: |
| `free` (default) | Catalogs, custom hardware and both calculation formats | 8 |
| `pro` | Free plus GPU and ASIC revenue history | 10 |
| `business` | Pro plus coin and NiceHash statistics history | 12 |

Set `WHATTOMINE_API_TOKEN` in your environment, choose a tier your subscription
supports and pass `--live` explicitly. Run from the repository root.

```sh
uv run --locked --group test pytest tests/live --live --tier free -rs
```

To run just one resource, point pytest at its module. For example, this
checks the GPU catalog and revenue history in at most two requests.

```sh
uv run --locked --group test pytest tests/live/resource/test_gpus.py --live --tier pro -rs
```

Run serially. Retries are disabled, and history tests reuse results from
the same run to find IDs. The preview includes any prerequisite requests.

Add `--record` to save response metadata and successful public JSON bodies
in the Git-ignored `.live/<UTC timestamp>/` directory without extra requests.
Custom hardware and error responses get metadata only. Treat recordings as private.

## Project information

- [Contributing](https://github.com/archerpergande/whattomine-sdk-python/blob/main/CONTRIBUTING.md)
- [Reporting security issues](https://github.com/archerpergande/whattomine-sdk-python/blob/main/SECURITY.md)
- [MIT license](https://github.com/archerpergande/whattomine-sdk-python/blob/main/LICENSE)
