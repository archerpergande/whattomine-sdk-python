# ADR 0002 · Domain packages and model ownership

**Status** Partially superseded by [ADR 0005](0005-code-generation.md)

The private package boundary still applies. The directory layout, model locations and resource base classes below describe the earlier implementation. Shared domain types now live in [hardware.py](../../src/unofficial_whattomine/_types/hardware.py) and [history.py](../../src/unofficial_whattomine/_types/history.py).

## Context

The first implementation separated operations and models into parallel domain packages. Even the small GPU catalog needed two directories and five modules. Changing a response meant jumping between trees and updating two sets of exports. GPU and ASIC history also share a payload, so placing every model in a single owning resource would create dependencies between otherwise independent resources.

Consumers need a single place to import model classes without knowing which internal package owns each type.

## Decision

Each resource owns its operations, request models, payloads and concrete responses. Use a single package under `_resources/` named after the client attribute. Keep genuinely shared types and parameter helpers in `_common/`.

For example, the original GPU package grouped `client.gpus.list()` with its `GPU` and `GPUsResponse` types. Both GPU and ASIC history return the same `RevenueHistoryResponse` from [_common/response.py](../../src/unofficial_whattomine/_common/response.py).

### Resource layout

Choose the module layout independently for each domain. Both layouts follow the handwritten sync and async approach in [ADR 0001](0001-sync-and-async.md).

- **Small domains** keep the shared base and both concrete resource classes together in `resource.py`. This makes paired methods easy to compare.
- **Larger domains** can split shared request builders and parsers into `base.py`, synchronous methods into `sync.py` and asynchronous methods into `async_.py`. Split when the shared logic or number of methods makes the file hard to navigate. Python reserves `async` as a keyword, so `async_.py` supports ordinary imports such as `from .async_ import AsyncGPUs`.

Keep `__init__.py` focused on exports. Clients import resource classes from the domain package so switching layouts requires no client changes.

### Model ownership

Start with one `models.py` per resource. Keep a type local while only that resource uses it. Move it to `_common/` when independent resources need the same API concept. Similar field names alone do not establish shared meaning.

| Location | Responsibility |
| --- | --- |
| `_resources/coins/models.py` | Coins, exchanges, coin statistics and their response types |
| `_resources/calculations/models.py` | Algorithm settings, calculation requests, results and responses |
| `_common/models.py` | Pydantic validation defaults, hardware types, coin references and shared history structures |
| `_common/response.py` | `Response`, `RateLimit` and `RevenueHistoryResponse` per [ADR 0003](0003-response-metadata.md) |
| `_common/params.py` | ID validation, date serialization and hardware history filters |

Resource methods import local types from `.models`. Local models may import common types. Keep `_common/` independent of resource packages, clients and the backend. The backend accepts a response class from the resource without importing domain implementations.

## Consequences

- Contributors can change a resource and its payloads in one directory. A domain can split its model module later without changing its package exports.
- Import clients and public model types directly from `unofficial_whattomine`. Exceptions are also available from `unofficial_whattomine.exceptions`.
- The `_resources` and `_common` packages are private implementation details. There is no separate public model namespace.
- Shared model changes affect multiple consumers. Review each affected resource when modifying a shared type.

## Other options considered

### A. One package per resource and a root `_models.py`

A possible layout under `src/unofficial_whattomine/` follows. Each domain would contain an `__init__.py`, a resource implementation and its models.

```text
unofficial_whattomine/
    _models.py
    algorithms/
        resource.py
        models.py
    calculations/
        resource.py
        models.py
    gpus/
        resource.py
        models.py
    asics/
    custom_gpus/
    custom_asics/
    coins/
    nicehash/
```

The package name matches the client attribute. A developer can find the GPU route and its parameters in `gpus/resource.py`.

| Candidate owner | Examples | Reason |
| --- | --- | --- |
| `gpus/models.py` | `GPU` | Stock GPU catalog |
| `calculations/models.py` | `AlgorithmSetting`, `CalculationRequest`, `CalculationResult` | Calculation inputs and outputs, despite the algorithm terminology |
| `coins/models.py` | `Coin`, `Exchange`, `CoinStat`, `CoinStatsHistory` | Coin catalog and statistics |
| `nicehash/models.py` | `NiceHashStat`, `NiceHashStatsHistory` | NiceHash statistics |
| `_models.py` | `CoinReference`, `HardwareAlgorithm`, `RevenueHistoryEntry` | Used across multiple resource packages |
| `_models.py` | Validation defaults, `RateLimit`, `Response` | Shared across domains and transport code |

This is viable if shared types have no dependency on domain modules. For example, `CoinReference` can stand alone even though both stock hardware histories and NiceHash results refer to coins. If it imported the full `Coin` model, the coin domain could end up importing itself through the shared module.

Internal modules would import definitions directly to avoid cycles through the public exports. The cost is maintaining those exports and keeping the shared file from accumulating unrelated domain details.

### B. Group related resources under broader domains

A `hardware/` package could own `gpus.py`, `asics.py`, `custom_gpus.py`, `custom_asics.py` and a common `models.py`. The public client attributes could stay unchanged. Coins, NiceHash, calculations and algorithms could retain their own packages.

Hardware algorithms, base fields and revenue history would stay together. The root shared module would need fewer types. The tradeoff is that finding `client.custom_gpus` requires knowing it belongs under hardware. Grouping also risks recreating a large models file within that domain.

### C. Parallel resource and model packages (previous implementation)

Matching directories under `resources/` and `models/` made it easy to browse all models together. Each new domain also required two packages and separate import wiring. The revised layout retains a single model import surface through re-exports while keeping definitions alongside resource behavior.
