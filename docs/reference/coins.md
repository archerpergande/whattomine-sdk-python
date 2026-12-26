# Coins

Use a coin's `id` to request network statistics on a Business plan.
Its `tag` filters [GPU](gpus.md) and [ASIC](asics.md) revenue history.
The catalog includes exchange quotes when the service reports them.

Use an [open client](../quickstart.md#make-your-first-request) for these calls.

=== "Sync"

    ```python
    coins = client.coins.list()
    for coin in coins.data:
        print(coin.tag, coin.name)

    # Business plan
    if coins.data:
        stats = client.coins.stats_history(coins.data[0].id)
        for day in stats.data.data:
            print(day.date, day.difficulty)
    ```

=== "Async"

    ```python
    coins = await client.coins.list()
    for coin in coins.data:
        print(coin.tag, coin.name)

    # Business plan
    if coins.data:
        stats = await client.coins.stats_history(coins.data[0].id)
        for day in stats.data.data:
            print(day.date, day.difficulty)
    ```

::: client.coins.list
    options:
      show_root_full_path: true

::: client.coins.stats_history
    options:
      show_root_full_path: true

## Types

::: unofficial_whattomine.CoinsResponse
    options:
      heading_level: 3

::: unofficial_whattomine.Coin
    options:
      heading_level: 3

::: unofficial_whattomine.Exchange
    options:
      heading_level: 3

::: unofficial_whattomine.CoinStatsHistoryResponse
    options:
      heading_level: 3

::: unofficial_whattomine.CoinStatsHistory
    options:
      heading_level: 3

::: unofficial_whattomine.CoinStat
    options:
      heading_level: 3
