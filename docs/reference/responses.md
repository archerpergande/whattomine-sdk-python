# Responses and shared types

All v1 operations return a concrete `RateLimitedResponse` with a typed
`data` field. Each resource page describes its payload. The metadata below
is shared across both clients.

::: unofficial_whattomine.Response

::: unofficial_whattomine.RateLimitedResponse

::: unofficial_whattomine.RateLimit

## Hardware and history

Stock and custom devices report a list of algorithm measurements.
Both stock catalogs use the same daily revenue format. See the
[history guide](../guides/history.md) for selecting IDs and dates.

::: unofficial_whattomine.HardwareAlgorithm
    options:
      heading_level: 3

::: unofficial_whattomine.RevenueHistoryResponse
    options:
      heading_level: 3

::: unofficial_whattomine.RevenueHistoryEntry
    options:
      heading_level: 3

::: unofficial_whattomine.CoinReference
    options:
      heading_level: 3
