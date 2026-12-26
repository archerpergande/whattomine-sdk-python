# ADR 0001 · Maintaining sync and async clients

**Status** Superseded by [ADR 0005](0005-code-generation.md)

## Context

`WhatToMine` and `AsyncWhatToMine` expose the same 12 operations. They need matching parameter names, serialization, return types after awaiting, and error behavior. Each accepts a matching caller-owned HTTP client. Async callers also need cancellation during requests and retry waits.

The original client wired each operation four times across sync, async, data-only and metadata access. The callbacks hid the endpoint and return type. The first refactor introduced explicit methods for both clients.

Both options below use native sync and async HTTP pools. A backend handles authentication, HTTP execution, retries and cleanup. Resource code describes the API operation. Neither approach requires a synchronous caller to manage an event loop.

## Decision

Handwrite both clients. Each client owns its concrete backend and uses the same settings and lifecycle helpers. Resource base classes share request construction, and the backend shares response parsing. Keep HTTP execution, retry waits and connection cleanup native to each client.

With 12 operations, maintaining two short methods per operation costs less than introducing a generator, transformation rules and a regeneration workflow. Both implementations remain directly editable and easy to trace.

[ADR 0002](0002-domain-packages.md) covers the placement of endpoint-specific helpers. [ADR 0003](0003-response-metadata.md) defines the response interface.

## Consequences

- Changes to request encoding or model validation have one implementation shared by both clients.
- Contributors must update both method signatures and forward the same arguments. Review and future parity tests should check optional parameters, returned models and exceptions across both clients.
- We can revisit generation with a tool such as `unasync` if the API grows, the implementations drift, or maintainers prefer a different workflow. Keeping I/O separate from shared helpers makes it possible to migrate the paired methods without rewriting the request builders and parsers.

## Options considered

### A. Handwrite both methods and share non-I/O helpers

Place endpoint-specific helpers on a resource base such as `_GPUsBase`. The original `BaseClient` only constructed settings and checked whether the backend was closed. Sharing those functions directly lets each client keep its concrete backend type without narrowing an inherited mutable attribute.

These illustrative methods use the same request builder and parser.

```python
class GPUs(_GPUsBase):
    def history(self, gpu_id: int, *, coin_tag: str | None = None) -> RevenueHistoryResponse:
        request = self._build_history(gpu_id, coin_tag)
        return self._parse_history(self._backend.send(request))


class AsyncGPUs(_GPUsBase):
    async def history(self, gpu_id: int, *, coin_tag: str | None = None) -> RevenueHistoryResponse:
        request = self._build_history(gpu_id, coin_tag)
        return self._parse_history(await self._backend.send(request))
```

- Both entry points are ordinary editable Python. The HTTP loops can use their own sleep, close and cancellation behavior.
- A shared builder keeps filters and URL encoding consistent. A shared parser gives both methods the same model validation.
- Each signature and delegation call must be maintained twice. A new `coin_tag` argument could be forwarded by one method and silently dropped by the other.
- Inherited helpers add a lookup step. If they need no instance state, functions in the same module offer the same reuse without a class hierarchy.

### B. Generate sync code from async source

Write the async implementation once and transform it during development with a tool such as `unasync`. The input is Python source. The OpenAPI contract remains the reference for wire behavior.

- A change to an endpoint signature or query parameter has one editable source. Generated sync methods can still have concrete signatures and return types.
- The transformation must cover client and resource names, HTTP imports, context managers, `aclose()`, retry sleeps, and documentation examples. Removing `await` alone cannot turn an async sleep into a blocking delay.
- Checked-in output makes the sync code available to readers and type checkers immediately. It creates larger diffs and needs a regeneration check in CI. Build-time generation instead requires local tooling for source navigation and reproducible wheel and source builds.
- Async-only control flow may require separate handwritten transport code. Generating only resource methods would narrow the transformation but leave two HTTP loops to maintain.

