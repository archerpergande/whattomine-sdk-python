# ADR 0003 · Access to response headers and monthly quota

**Status** Accepted · Implemented

## Context

The [WhatToMine API documentation](../../whattomine-api/docs/api_documentation.md) describes three monthly quota headers. The SDK maps `X-RateLimit-Limit`, `X-RateLimit-Used` and `X-RateLimit-Remaining` to required nonnegative integers on `RateLimit`. Zero is a valid count.

A script may only want to iterate over coins. A service running concurrent requests may need to associate a quota observation with each call. A diagnostics tool may need a header the SDK does not yet recognize. These are different requirements.

The original draft returned `list[Coin]` from `client.coins.list()` and provided a separate `with_response` interface for metadata. HTTP failures already carried quota through [APIError](0004-public-exceptions.md).

A shared `client.last_response` can be overwritten by another request before the caller reads it. Concurrent responses may also arrive out of order. A quota observation describes one response and cannot guarantee the balance available for a later request.

## Decision

Every successful operation returns a concrete Pydantic response model. The shared `Response` base defines the metadata. Each subclass declares a single `data` field with the type of the API payload. This keeps the response namespace consistent across domains and gives both clients the same result type after awaiting an async call.

```python
class Response(BaseModel):
    received_at: datetime
    rate_limit: RateLimit


class CoinsResponse(Response):
    data: list[Coin]


class CoinStatsHistoryResponse(Response):
    data: CoinStatsHistory
```

The base `Response` declares only `received_at`. All current operation responses inherit from `RateLimitedResponse`, which requires a complete `RateLimit`. A future operation without quota metadata can inherit directly from `Response`. The backend validates all three counts for rate-limited responses and HTTP 429. Missing or invalid counts raise `ResponseValidationError`. See [ADR 0004](0004-public-exceptions.md) for HTTP errors.

```python
response = client.coins.list()
for coin in response.data:
    print(coin.name)

print(response.rate_limit.remaining)
```

For array endpoints, `.data` holds an ordinary Python list. For coin and NiceHash statistics, `.data` holds the complete history object. The API itself calls the daily records `data`, so a local name makes the two levels clear.

```python
response = await client.coins.stats_history(coin_id)
history = response.data
print(history.start_date, history.end_date)
for day in history.data:
    print(day.date, day.difficulty)
```

## Consequences

- Each concurrent call retains its own quota observation and timestamp. No client-level cache, request ordering or initial-state exception is needed.
- This changes the draft API. Callers that previously iterated over `client.coins.list()` must use `client.coins.list().data`. Callers using `client.with_response.coins.list()` can drop `with_response`. This supersedes the parallel interface in the [original design](../design.md).
- Resource methods have one return type each. The backend wraps the decoded payload once. Domain models and list elements stay independent of HTTP metadata.
- All 12 operations in the [current contract](../../whattomine-api/spec/openapi.yaml) have a single successful status, HTTP 200. The backend checks it before returning a response, so successful models omit `status_code` and `ok()`. HTTP failures retain `APIError.status_code`. Revisit this decision if an operation gains multiple successful outcomes that callers need to distinguish.
- Consumers can read parsed quota and receipt time. Arbitrary header access remains deferred.

## Options considered

### A. Keep the parallel response interface

```python
coins = client.coins.list()
response = client.with_response.coins.list()
```

Each call has a predictable return type. Access works consistently across every resource without changing existing callers. The current implementation registers the same resource methods in four places across both client variants. Retaining this API would require weighing the cost of maintaining or generating those bindings.

### B. Add explicit methods on each resource

```python
response = client.coins.list_with_response()
```

The option is discoverable beside `list()` and keeps concrete types. A data-only method can unwrap the result of the metadata method without an extra HTTP call. This doubles the public method count and requires matching parameter lists and documentation.

### C. Use a keyword-only flag

```python
response = client.coins.list(with_response=True)
```

Both paths are visible at the call site and share one implementation. Precise static types require overloads for literal true and false. A runtime boolean leaves callers with a union of data and response types. That complexity applies to every sync and async operation.

### D. Offer a response hook

An optional callback could observe quota or headers while the resource method always returns data. This suits metrics collection. Callers making a decision about a specific result would need a way to correlate observations. Hook behavior during retries, failures, async cancellation and callback exceptions would also need definition.

### E. Always return a response object (selected)

```python
coins = client.coins.list().data
```

One consistent object gives all callers access to metadata. Every ordinary call now requires unwrapping, and existing code that iterates directly over a list would break.

### F. Cache quota on the client

A synchronous `client.rate_limit()` accessor would keep resource results unchanged. It would need to handle calls before any response arrives. Request sequence numbers cannot establish server processing order, and comparing usage counts becomes ambiguous at a monthly reset. Neither approach reliably associates an observation with a particular concurrent call.

### G. Attach metadata to list subclasses

Custom collections would preserve direct iteration but would require separate handling for structured payloads. Copying or slicing a list could also lose the metadata. A plain list inside `.data` keeps collection behavior predictable.

### Metadata scope across these options

| Payload | Benefit | Cost |
| --- | --- | --- |
| Parsed quota and receipt time | Small, typed interface independent of the HTTP library | No access to unknown headers |
| Also include a read-only copy of response headers | Callers can inspect new service headers | Define case-insensitive lookup, repeated values and sensitive-header handling |
| Expose the underlying HTTP response | Full HTTP diagnostics | Couples the API to the transport and may expose the authenticated request |

