# Exceptions

Import SDK failures from `unofficial_whattomine.exceptions`.
Catch `WhatToMineError` for all SDK failures or use a specific subclass
as shown in the [error handling guide](../guides/errors.md).
Constructing a request model directly can also raise `pydantic.ValidationError`.

```text
WhatToMineError
├── ConfigurationError
├── InvalidRequestError
├── ResponseValidationError
├── TransportError
│   └── TimeoutError
└── APIError
    ├── AuthenticationError
    ├── SubscriptionRequiredError
    └── RateLimitExceededError
```

::: unofficial_whattomine.exceptions.WhatToMineError

::: unofficial_whattomine.exceptions.ConfigurationError

::: unofficial_whattomine.exceptions.InvalidRequestError

::: unofficial_whattomine.exceptions.ResponseValidationError

::: unofficial_whattomine.exceptions.TransportError

::: unofficial_whattomine.exceptions.TimeoutError

::: unofficial_whattomine.exceptions.APIError

::: unofficial_whattomine.exceptions.AuthenticationError

::: unofficial_whattomine.exceptions.SubscriptionRequiredError

::: unofficial_whattomine.exceptions.RateLimitExceededError
