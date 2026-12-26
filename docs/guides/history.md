# Read historical data

Start with the kind of observation you need. Hardware revenue and network
statistics use different identifiers and return different shapes.

| Question | Source of the ID | Plan |
| --- | --- | --- |
| What did a device earn? | Stock [GPUs](../reference/gpus.md) or [ASICs](../reference/asics.md) | Paid |
| How did network difficulty change? | [Coins](../reference/coins.md) | Business |
| How did rental prices change? | A calculation row tagged [NICEHASH](../reference/nicehash.md) | Business |

## Follow a device

Choose an ID from the stock catalog. Leave out `coin_tag` to let the service
select the highest-revenue coin each day. The selected ticker may change,
so print it alongside each amount.

```python
from unofficial_whattomine import WhatToMine

with WhatToMine() as client:
    devices = client.gpus.list().data
    if devices:
        history = client.gpus.history(devices[0].id)
        for day in history.data:
            print(day.date, day.coin.tag, day.revenue24_usd)
```

For a single coin, pass its ticker as `coin_tag`. Custom configurations
have their own IDs. Use a stock device ID for both hardware history methods.

## Inspect a date range

Coin and NiceHash statistics include the date range as well as daily rows.
Pass `datetime.date` values, omitting either bound to use the service default.
The service may shorten the requested interval to fit the available data.

```python
from datetime import date
from unofficial_whattomine import WhatToMine

with WhatToMine() as client:
    coins = client.coins.list().data
    if coins:
        response = client.coins.stats_history(
            coins[0].id,
            start_date=date(2025, 12, 1),
            end_date=date(2025, 12, 31),
        )
        history = response.data
        print(history.start_date, history.end_date)
        for day in history.data:
            print(day.date, day.difficulty, day.nethash)
```

The outer `response.data` holds the history object. Its `history.data`
holds the daily rows. Use `min_date` and `max_date` to see which dates
are available for another request.
