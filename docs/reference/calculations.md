# Calculations

Both methods return the same result type. Use POST for numeric settings or
GET for shorthand inputs with unit suffixes. See [compare profitability](../guides/profitability.md)
for input units and fee precedence. Each example below makes two requests.

Use an [open client](../quickstart.md#make-your-first-request) for these calls.

=== "Sync"

    ```python
    from unofficial_whattomine import AlgorithmSetting, CalculationRequest

    setting = AlgorithmSetting(algorithm="sha256", power=3500, hashrate=110_000_000_000_000)
    request = CalculationRequest(settings=[setting], cost=0.10)
    result = client.calculations.calculate(request=request)
    for row in result.data:
        print(row.tag, row.profit24)

    query = client.calculations.calculate_query(
        settings={"sha256": "3500|110T"}, cost=0.10
    )
    ```

=== "Async"

    ```python
    from unofficial_whattomine import AlgorithmSetting, CalculationRequest

    setting = AlgorithmSetting(algorithm="sha256", power=3500, hashrate=110_000_000_000_000)
    request = CalculationRequest(settings=[setting], cost=0.10)
    result = await client.calculations.calculate(request=request)
    for row in result.data:
        print(row.tag, row.profit24)

    query = await client.calculations.calculate_query(
        settings={"sha256": "3500|110T"}, cost=0.10
    )
    ```

::: client.calculations.calculate
    options:
      show_root_full_path: true

::: client.calculations.calculate_query
    options:
      show_root_full_path: true

## Types

::: unofficial_whattomine.AlgorithmSetting
    options:
      heading_level: 3

::: unofficial_whattomine.CalculationRequest
    options:
      heading_level: 3

::: unofficial_whattomine.CalculationResponse
    options:
      heading_level: 3

::: unofficial_whattomine.CalculationResult
    options:
      heading_level: 3
