# ADR 0004 · Public exception namespace

**Status** Accepted · Implemented

## Context

Both clients share one exception hierarchy. Exporting every class alongside clients and models makes the package root harder to scan and gives each exception two public import paths.

## Decision

Expose the [exceptions module](../../src/unofficial_whattomine/exceptions.py) as `unofficial_whattomine.exceptions`. Importing `unofficial_whattomine` makes the module available. Keep individual exception classes out of the package root.

```python
import unofficial_whattomine
from unofficial_whattomine.exceptions import RateLimitExceededError, WhatToMineError

assert RateLimitExceededError is unofficial_whattomine.exceptions.RateLimitExceededError
assert issubclass(RateLimitExceededError, WhatToMineError)
```

Preserve the existing hierarchy and status mappings.

```text
WhatToMineError
├── ConfigurationError
├── InvalidRequestError
├── ResponseValidationError
├── TransportError
│   └── TimeoutError
└── APIError
    ├── AuthenticationError           (401)
    ├── SubscriptionRequiredError     (402)
    └── RateLimitExceededError                (429)
```

Both clients raise the same classes. `APIError` carries `operation` and `status_code`. Only `RateLimitExceededError` adds the required `rate_limit` snapshot defined in [ADR 0003](0003-response-metadata.md). An HTTP 429 with invalid or missing counts raises `ResponseValidationError` with the HTTP 429 `APIError` as its cause. Keep credentials and response bodies out of error messages.

## Consequences

- Callers using the draft package-root imports must switch to `unofficial_whattomine.exceptions`. The exception hierarchy and catch behavior stay the same.
- Qualified names such as `unofficial_whattomine.exceptions.TimeoutError` distinguish SDK errors from Python's built-in `TimeoutError`.
- Public names, inheritance relationships and documented attributes become compatibility commitments. New public exceptions need matching exports and documentation.
- Direct construction of an invalid Pydantic model can still raise `pydantic.ValidationError`. The SDK base exception covers failures raised by SDK operations.
