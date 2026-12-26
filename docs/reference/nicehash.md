# NiceHash

On a Business plan, use the ID of a [calculation](calculations.md) result
tagged `NICEHASH`. The example skips the history request when the calculation
returns no matching row.

Use an [open client](../quickstart.md#make-your-first-request) for these calls.

=== "Sync"

    ```python
    results = client.calculations.calculate_query(settings={"lrev2": "1500|145M"})
    entry = next((row for row in results.data if row.tag == "NICEHASH"), None)
    if entry is not None:
        response = client.nicehash.stats_history(entry.id)
        history = response.data
        for day in history.data:
            print(day.date, day.speed, day.price)
    ```

=== "Async"

    ```python
    results = await client.calculations.calculate_query(settings={"lrev2": "1500|145M"})
    entry = next((row for row in results.data if row.tag == "NICEHASH"), None)
    if entry is not None:
        response = await client.nicehash.stats_history(entry.id)
        history = response.data
        for day in history.data:
            print(day.date, day.speed, day.price)
    ```

::: client.nicehash.stats_history
    options:
      show_root_full_path: true

## Types

::: unofficial_whattomine.NiceHashStatsHistoryResponse
    options:
      heading_level: 3

::: unofficial_whattomine.NiceHashStatsHistory
    options:
      heading_level: 3

::: unofficial_whattomine.NiceHashStat
    options:
      heading_level: 3
