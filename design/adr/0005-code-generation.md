# ADR 0005 Â· Code generation and source ownership

**Status** Accepted Â· Implemented

## Context

[ADR 0001](0001-sync-and-async.md) paired handwritten methods with shared base
classes. This required two edits for every signature or documentation change.
In a trial, unasyncd 0.10.1 reproduced the synchronous calculations resource
from its asynchronous counterpart after Ruff cleaned up imports.

### Why we rejected full OpenAPI client generation

We ran openapi-python-client 0.30.0 on the [v1.0.0 contract](../../whattomine-api/spec/openapi.yaml)
with `--meta none`. It produced modules for all 12 operations, but the generated
`GET /calculate` query builder accepted only `cost` and `fee`. The contract
describes the dynamic algorithm keys in prose. Only the two fixed keys appear
in the formal query parameter list. The generated method could not express
`eth=2000|100G|0.5` through its typed signature.

The [calculation resource](../../src/unofficial_whattomine/_async/resources/calculations.py)
therefore owns shorthand validation and encoding for both clients. Any future
OpenAPI generator evaluation should verify the actual outgoing query for
multiple dynamic keys, optional algorithm fees and zero global fees.

## Decision

Maintain one Python execution layer in `_async/`. Generate all of `_sync/`,
including package initializers, the client, backend and resource methods,
using [tools/generate_sync.py](../../tools/generate_sync.py). This supersedes
ADR 0001 and the directory layout in [ADR 0002](0002-domain-packages.md).

The generator uses the pinned unasyncd transformer and Ruff. It translates
client, backend and resource class names, HTTP client types, context managers, response reads,
retry sleeps, cleanup methods and docstrings. Relative imports resolve to
the matching execution layer. Each backend uses its native HTTP client.
Prefix asynchronous execution classes with `Async` (for example, `AsyncCoins`
and `AsyncBackend`). Generated classes use `Coins` and `Backend`.
Resource methods construct their own requests without resource base classes.

Keep WhatToMine payloads and concrete responses in `_types/<domain>.py`.
Types shared by several domains, such as hardware performance and revenue
history, live in [hardware.py](../../src/unofficial_whattomine/_types/hardware.py) and [history.py](../../src/unofficial_whattomine/_types/history.py).
Keep validation policies and response metadata in `_common/` and exceptions
in `exceptions.py`. Root exports remain the public
interface. Both execution layers must return instances of the same model
classes and raise the same exceptions.

Mirror the same boundary in `tests/unit/` and `tests/integration/`. Generate
each `_sync/` tree from its sibling `_async/`, including client fixtures. A mirrored test must exercise
the same behavior in both clients. Write it as `async def test_async_<behavior>`
and generate `def test_<behavior>`. Keep shared helpers, public API comparisons
and execution-specific tests outside the mirrored directories.

## Consequences

- Run `uv run --locked --group codegen python tools/generate_sync.py` after
  editing async source. Review and include the generated changes together.
- CI runs the same command with `--check` to detect missing, changed and
  orphaned modules. The generator reports orphans for manual review.
- Include both implementations in distributions. Consumers need no generator.
- Regeneration checks source consistency. Changes to async control flow still
  require behavioral checks of sync and async cleanup, cancellation, retries,
  request encoding and error handling.
