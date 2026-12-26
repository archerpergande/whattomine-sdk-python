# Architecture decision records

These records revisit the [original SDK design](../design.md). **Open** records document tradeoffs for review. **Accepted** records describe agreed behavior, which may still need implementation.

| Record | Status | Question |
| --- | --- | --- |
| [0001 · Sync and async implementations](0001-sync-and-async.md) | Superseded by 0005 | Should we share handwritten helpers or generate the sync implementation? |
| [0002 · Domain packages and model ownership](0002-domain-packages.md) | Partially superseded by 0005 | Which code belongs with each resource and which types should be shared? |
| [0003 · Response headers and quota](0003-response-metadata.md) | Accepted | How do typed responses expose payloads and per-request metadata? |
| [0004 · Public exceptions](0004-public-exceptions.md) | Accepted | Where can callers import and catch SDK errors? |
| [0005 · Code generation and source ownership](0005-code-generation.md) | Accepted | How do we maintain the execution layers and shared models? |
