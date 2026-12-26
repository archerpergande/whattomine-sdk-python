# Handle quotas and errors

Every successful v1 call carries the monthly quota reported with that
response. Read `result.rate_limit.remaining` before deciding whether to
start another batch. A value of zero means the quota is exhausted.

```python
from unofficial_whattomine import WhatToMine
from unofficial_whattomine.exceptions import (
    APIError,
    RateLimitExceededError,
    ResponseValidationError,
    TransportError,
)

with WhatToMine() as client:
    try:
        result = client.coins.list()
    except RateLimitExceededError as error:
        print("Monthly allowance exhausted", error.rate_limit.limit)
    except APIError as error:
        print(error.operation, error.status_code)
    except ResponseValidationError:
        print("Unexpected response body or quota headers")
    except TransportError:
        print("Request could not complete")
    else:
        print(len(result.data), "coins")
        print(result.rate_limit.remaining, "requests left")
```

## Choose a recovery action

| Failure | What to check |
| --- | --- |
| `ConfigurationError` | Verify the token and client settings. A closed client cannot be reused. |
| `InvalidRequestError` | Correct the operation arguments before trying again. |
| `AuthenticationError` (401) | Check the API token supplied to the client. |
| `SubscriptionRequiredError` (402) | Check whether the plan includes this operation. |
| `RateLimitExceededError` (429) | Pause requests until the monthly quota is available again. |
| `TimeoutError` or `TransportError` | Check connectivity and the [retry settings](configuration.md). |

Catch specific exceptions before their base classes. Only
`RateLimitExceededError` supplies quota information on an HTTP failure.
If a 429 response lacks valid counts, the client raises
`ResponseValidationError` with an `APIError` as its cause.

Concurrent calls may finish out of order. Keep each quota snapshot with its
[response](../reference/responses.md). A snapshot does not reserve requests
or predict the next response. See the [exception reference](../reference/exceptions.md)
for the complete hierarchy.
