# Changelog

## 1.0.0 (unreleased)

- The distribution is `unofficial-whattomine` and the import is `unofficial_whattomine`.
- Added typed sync and async clients for the 12 operations in the v1.0.0 contract.
- Added SDK errors and optional retries for transient GET failures.
- Added `RateLimitedResponse` and `RateLimitExceededError` with complete integer quota snapshots.
  Read `response.data` for the payload and `response.received_at` for its UTC timestamp.
- Exposed clients and model types at the package root. Exception classes
  are available only through `unofficial_whattomine.exceptions`.
