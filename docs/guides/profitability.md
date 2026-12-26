# Compare profitability

Start with a device's measured power and hashrate. For a new integration,
use a [structured calculation](../reference/calculations.md). It accepts
numeric inputs and validates them before sending a POST request.

## Choose the units

| Input | Example | Meaning |
| --- | --- | --- |
| `algorithm` | `"sha256"` | The [algorithm identifier](../reference/algorithms.md) from `param_name` |
| `hashrate` | `110_000_000_000_000` | 110 TH/s expressed in hashes per second |
| `power` | `3500` | Watts drawn by the device |
| `cost` | `0.10` | Electricity price per kilowatt-hour |
| `fee` | `0.5` | Half a percent |

## Rank estimates

This device uses a 0.5% fee for SHA-256. That value overrides the 1% global
fee. If neither is supplied, the service uses the coin's default. Specify
`fee=0` to request a zero fee.

```python
from unofficial_whattomine import AlgorithmSetting, CalculationRequest, WhatToMine

request = CalculationRequest(
    settings=[
        AlgorithmSetting(
            algorithm="sha256",
            power=3500,
            hashrate=110_000_000_000_000,
            fee=0.5,
        )
    ],
    cost=0.10,
    fee=1,
)

with WhatToMine() as client:
    rows = client.calculations.calculate(request=request).data

for row in sorted(rows, key=lambda item: item.profit24, reverse=True):
    print(row.tag, row.profit24)
```

Compare `profit24` across entries using the same time window. Results are
estimates. Monetary values use `Decimal` to retain precision. Leaving an
optional input unset omits it from JSON. Explicit `None` sends JSON null.

## Reuse shorthand settings

For existing WhatToMine query strings, pass one setting per algorithm
as `power|hashrateUnit` or `power|hashrateUnit|fee`. The client encodes the
separators. Pass the values unescaped.

```python
from unofficial_whattomine import WhatToMine

with WhatToMine() as client:
    response = client.calculations.calculate_query(
        settings={"lrev2": "1500|145M", "eth": "2000|100G|0.5"},
        cost=0.10,
        fee=0,
    )
```

The shorthand method uses GET. If you run against the v1.0.0 strict contract
mock, it rejects dynamic keys such as `eth`. Use the structured POST example
to try a complete calculation against that mock.
