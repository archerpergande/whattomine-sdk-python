# Changelog

## 1.0.0 (2026-12-26)

Initial release of the unofficial WhatToMine v1 client for Python 3.11 and later.
Install `unofficial-whattomine` and import `unofficial_whattomine`.

- `WhatToMine` and `AsyncWhatToMine` support all 12 API operations, including
  profitability calculations, hardware catalogs and historical statistics.
- Typed responses expose the payload through `response.data`, the UTC receipt
  time through `response.received_at` and monthly usage through `response.rate_limit`.
- `unofficial_whattomine.exceptions` provides specific errors for authentication,
  subscription requirements, quota exhaustion, transport failures and invalid
  responses. `RateLimitExceededError` includes the monthly quota snapshot.
- Both clients support configurable timeouts and optional retries for transient
  GET failures. Retries are disabled by default.
