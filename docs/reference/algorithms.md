# Algorithms

Use `param_name` to identify an algorithm in [calculations](calculations.md).
The display name is intended for people reading the results.

Use an [open client](../quickstart.md#make-your-first-request) for these calls.

=== "Sync"

    ```python
    algorithms = client.algorithms.list()
    for item in algorithms.data:
        print(item.name, item.param_name)
    ```

=== "Async"

    ```python
    algorithms = await client.algorithms.list()
    for item in algorithms.data:
        print(item.name, item.param_name)
    ```

::: client.algorithms.list
    options:
      show_root_full_path: true

## Types

::: unofficial_whattomine.AlgorithmsResponse
    options:
      heading_level: 3

::: unofficial_whattomine.Algorithm
    options:
      heading_level: 3
