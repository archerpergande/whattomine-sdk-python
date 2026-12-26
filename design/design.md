# Unofficial WhatToMine Python client design

**SDK architecture** · Unofficial SDK for WhatToMine API v1

The first release should let a Python script and an async service use the same models and method names for all 12 operations. The main workflow is to discover algorithms, supply hardware settings, compare profitability, and inspect historical data. WhatToMine performs the calculations. The SDK handles HTTP, validation, and conversion to Python types.

The [architecture decision records](adr/README.md) document the choices behind the client and response interfaces.

## Using the SDK

Distribution `unofficial-whattomine`, import `unofficial_whattomine`, Python 3.11+. Set `WHATTOMINE_API_TOKEN` or pass `api_token=` explicitly. Reuse a client across calls.

```python
from unofficial_whattomine import AlgorithmSetting, CalculationRequest, WhatToMine

with WhatToMine() as client:
    algorithms = client.algorithms.list().data
    sha256 = next(a for a in algorithms if a.param_name == "sha256")
    request = CalculationRequest(
        cost=0.10,
        fee=1,
        settings=[
            AlgorithmSetting(
                algorithm=sha256.param_name,
                power=3500,
                hashrate=110_000_000_000_000,
                fee=0.5,
            )
        ],
    )
    results = client.calculations.calculate(request=request).data
    for result in sorted(results, key=lambda row: row.profit24, reverse=True):
        print(result.tag, result.profit24)
```

An async service can fetch independent catalogs concurrently. Keep each async client on one event loop.

```python
import asyncio
from unofficial_whattomine import AsyncWhatToMine

async def catalogs():
    async with AsyncWhatToMine() as client:
        return await asyncio.gather(client.gpus.list(), client.asics.list())
```

Both clients return the same Python values after the call completes. Only I/O methods require `await`. Model construction and resource access are synchronous.

## Operation map

All optional arguments are keyword-only. IDs are integers and may be positional. Brackets in the table mark optional arguments. A list is the full response array. The contract defines no pagination.

| HTTP operation | Method on either client | `response.data` |
| --- | --- | --- |
| GET /algorithms | `algorithms.list()` | `list[Algorithm]` |
| GET /coins | `coins.list()` | `list[Coin]` |
| GET /gpus | `gpus.list()` | `list[GPU]` |
| GET /asics | `asics.list()` | `list[ASIC]` |
| GET /custom_gpus | `custom_gpus.list()` | `list[CustomGPU]` |
| GET /custom_asics | `custom_asics.list()` | `list[CustomASIC]` |
| GET /gpus/{id}/history | `gpus.history(gpu_id, [coin_tag])` | `list[RevenueHistoryEntry]` |
| GET /asics/{id}/history | `asics.history(asic_id, [coin_tag])` | `list[RevenueHistoryEntry]` |
| GET /coins/{id}/stats_history | `coins.stats_history(coin_id, [start_date], [end_date])` | `CoinStatsHistory` |
| GET /nicehash/{id}/stats_history | `nicehash.stats_history(nicehash_id, [start_date], [end_date])` | `NiceHashStatsHistory` |
| GET /calculate | `calculations.calculate_query(settings=…, [cost], [fee])` | `list[CalculationResult]` |
| POST /calculate | `calculations.calculate(request=…)` | `list[CalculationResult]` |

Stock hardware history requires a paid plan. Omit `coin_tag` to let the service select the highest daily revenue coin. Both statistics endpoints require Business access. Use a coin ID from `coins.list()` or a NiceHash ID from a calculation result tagged `NICEHASH`. Accept `datetime.date` bounds independently and send ISO dates. Leave defaults and clamping to the server. Preserve the returned range and daily observations.

### Two calculation formats

Prefer POST for structured inputs. Require at least one setting, a nonempty algorithm identifier, nonnegative watts and hashes per second, nonnegative cost when supplied, and fees in the inclusive range 0–100. An algorithm fee overrides the global percentage. Send JSON numbers and preserve integer hashrates. Use Pydantic's `exclude_unset=True` recursively so explicit nulls on nullable fields survive and absent fields stay absent. Zero is a meaningful value.

GET supports the shorthand found in existing WhatToMine URLs. Its dynamic keys appear in the operation description and [API examples](../whattomine-api/docs/api_documentation.md), outside the formal list of query parameters.

```python
results = client.calculations.calculate_query(
    settings={"lrev2": "1500|145M", "eth": "2000|100G|0.5"},
    cost=0.1,
    fee=1,
).data
```

Accept a mapping from algorithm `param_name` to `power|hashrateUnit` with an optional `|fee`. Pass each pair separately to the HTTP query encoder. Preserve unit suffixes and avoid inventing a fixed unit list. Reject collisions with `cost`, `fee`, and `api_token`. Omit query options set to `None`. Check the global fee bounds. GET declares no minimum for cost. Never silently switch between GET and POST.

## Implementation structure

Maintain the asynchronous implementation and generate the synchronous implementation with [unasyncd](adr/0005-code-generation.md). The pinned contract supplies API examples. Installation and runtime require no generator, submodule, Node.js or Docker.

| Under `src/unofficial_whattomine/` | Responsibility |
| --- | --- |
| `__init__.py`, `py.typed` | Export clients, models, and the `exceptions` module through `__all__`. Ship typing information. |
| `_async/client.py` | Configure the client, bind resources and manage the backend lifetime. |
| `_async/resources/<domain>.py` | Build requests and dispatch them to the backend. |
| `_async/backend.py` | Manage HTTPX2 connections, decode responses and translate errors. |
| `_sync/` | Generated mirror of the asynchronous implementation using native blocking I/O. |
| `_types/<domain>.py` | Define domain-specific Pydantic requests, payloads and concrete responses shared by both clients. |
| `_types/hardware.py` | Define device and algorithm types for stock and custom GPUs and ASICs. |
| `_types/history.py` | Define coin references, statistics history bounds and hardware revenue history. |
| `_common/` | Share model validation policies, response metadata, settings, retry policy and parameter helpers. |
| `exceptions.py` | Define the public exception hierarchy. |

Keep sleeps and network calls native to each client. Propagate task cancellation during requests and backoff.

Parse JSON fractional numbers directly into `Decimal` before model validation. Accept decimal strings where the schema permits them, including profitability, revenue, and network statistics. Preserve integer IDs and parse date fields as dates. Require fields marked required even when nullable. Allow extra response fields and future string values. Reject unknown request fields to catch typos. Keep request validation errors distinct from malformed service responses.

## Client behavior

Both constructors take keyword-only options.

| Option | Behavior |
| --- | --- |
| `api_token` | Explicit token takes precedence over the environment. Fail before I/O on missing or blank credentials. Use a dummy token for the mock. |
| `base_url` | Default `https://whattomine.com/api/v1`. Treat overrides as the complete API root. Append relative paths without losing the prefix. |
| `timeout` | Default 10 seconds per HTTP phase per attempt. Accept a positive number of seconds. This is not a total deadline. |
| `max_retries` | Default 0 to protect monthly quota. Allow 0–3 additional attempts for eligible GET failures. |
| `http_client` | Optional matching sync or async HTTP client for custom TLS, pooling, hooks, and tests. Caller retains ownership. |

Send `Authorization: Token <token>` on each request. Never put credentials in query parameters or mutate the supplied client's default headers. Disable redirect following per request. Require HTTPS except for loopback development. Keep tokens, bodies, and full URLs out of logs, exception messages, and object representations. Configure no logging handlers.

Use `close()` or `aclose()` for explicit cleanup. Context managers call the corresponding method. Closing twice is safe. After closing, reject new calls even when the borrowed pool remains open.

### Errors and quota

All SDK exceptions inherit from `WhatToMineError`. Callers can catch `APIError` for any HTTP failure. Expose the status and operation on that exception. Only `RateLimitExceededError` carries quota information. Keep raw response bodies out of the exception text.

| Condition | Exception | Automatic retry when enabled |
| --- | --- | --- |
| Invalid SDK configuration or arguments | `ConfigurationError` or `InvalidRequestError` | Never |
| HTTP 401 | `AuthenticationError` | Never |
| HTTP 402 | `SubscriptionRequiredError` | Never |
| HTTP 429 | `RateLimitExceededError` | Never, the documented quota is monthly |
| Other unexpected HTTP status | `APIError` | GET only for 502, 503, 504 |
| HTTP timeout or network failure | `TimeoutError` under `TransportError`, or `TransportError` | GET only for connect failures and connect/read timeouts |
| Invalid JSON or incompatible success payload | `ResponseValidationError` | Never |

Direct Pydantic model construction can raise `pydantic.ValidationError`. Wrap failures inside SDK methods in the appropriate SDK exception and chain transport causes. Handle unknown statuses and non-JSON error pages by status before decoding successful results.

Use exponential backoff with full jitter from zero to `min(2, 0.25 * 2**n)` seconds for retry index `n` starting at zero. Honor a valid longer `Retry-After` on eligible responses, giving up if it exceeds 10 seconds. Never replay POST automatically. The contract gives no idempotency guarantee.

The base `Response` carries `received_at`. All current operations use `RateLimitedResponse` subclasses with a typed payload and complete quota snapshot. Missing, malformed or negative counts on these results or HTTP 429 raise `ResponseValidationError`. A malformed 429 retains its HTTP status in a chained `APIError`.

## Planned acceptance checks

1. **Check the first request.** Verify authentication, URL construction, metadata, ownership and errors for `algorithms.list()` with both clients.
2. **Check calculations.** Exercise both formats. Capture outbound requests with `httpx2.MockTransport` and assert decoded query pairs, exact JSON types, nested omission versus null, zero fees, invalid settings, and high-precision results. Exercise the retry matrix with deterministic waits and confirm a failing POST sends once.
3. **Check catalogs and history.** Test both clients against every documented success example. Include one-sided dates, coin filters, nullable fields, subscription failures, unexpected statuses, new fields, malformed responses, cancellation, and secret redaction. Compare public method signatures and results across clients, including metadata access.
4. **Gate changes on contract tests.** Initialize the pinned submodule in CI. Validate the OpenAPI 3.1 document and references. Compare its method/path inventory to the test cases. Run both clients against the strict mock in a separate integration job. Include invalid requests and invalid stub registrations to prove validation is active. Confirm dynamic calculation keys with captured requests even if the mock ignores them. If strict validation rejects documented shorthand, record the discrepancy and retain the wire test.
5. **Check the distribution.** Run Ruff lint and format checks, strict mypy, pytest, and `uv build`. Install the wheel in isolation and check public imports, `py.typed`, and examples against the mock. Record tested Python versions, contract revision, and changelog. Confirm package name availability and license before publication.

### Reproducible integration setup

Run from the SDK repository root during development.

```sh
git submodule update --init --recursive
uv run --locked python tools/mock_server.py start
uv run --locked --group test pytest tests/integration
uv run --locked python tools/mock_server.py stop
```

The helper starts an isolated Compose project with strict validation and optional stubs.
It publishes the mock origin in `.env.test`. The process environment takes precedence.
Pytest only checks availability. Clients use the mock origin and a dummy token.
Run integration tests serially. The `mock_server` fixture registers finite-use
responses and removes remaining registrations by ID during teardown.

The pinned strict mock rejects dynamic keys such as `eth` and `sha256` on
`GET /calculate` with HTTP 400 because the formal parameter list omits them.
Keep dynamic key assertions at the unit transport boundary. Test `cost` and
`fee` on GET and structured settings on POST against the running container.

## Compatibility and evidence

The baseline is the [unofficial OpenAPI contract](../whattomine-api/spec/openapi.yaml) at submodule tag `v1.0.0`, commit `c220df362361cbfe5c713a77bb37efeea3f51a61`. The SDK major version follows the service API major version. SDK 1.x.x targets API v1. Minor and patch releases are independent of the contract submodule version. On each submodule update, review changed operations, schemas, examples, and coverage notes. Update tests and document any public interface changes before accepting the new pin.

The [coverage notes](../whattomine-api/spec/openapi_limitations.md) report live 401 checks only for algorithms and 402 checks for both Business history routes. Successful Business responses are based on published examples. Mock tests establish compatibility with those fixtures. Live precision, date clamping, invalid IDs, and unlisted status codes remain unverified. No default test contacts WhatToMine.
