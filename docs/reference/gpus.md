# GPUs

Choose a stock GPU ID for [revenue history](../guides/history.md).
A paid plan is required for history. Use [custom GPUs](custom-gpus.md)
for your own saved settings.

Use an [open client](../quickstart.md#make-your-first-request) for these calls.

=== "Sync"

    ```python
    devices = client.gpus.list()
    for device in devices.data:
        print(device.id, device.name)

    # Paid plan
    if devices.data:
        history = client.gpus.history(devices.data[0].id)
        for day in history.data:
            print(day.date, day.coin.tag, day.revenue24_usd)
    ```

=== "Async"

    ```python
    devices = await client.gpus.list()
    for device in devices.data:
        print(device.id, device.name)

    # Paid plan
    if devices.data:
        history = await client.gpus.history(devices.data[0].id)
        for day in history.data:
            print(day.date, day.coin.tag, day.revenue24_usd)
    ```

::: client.gpus.list
    options:
      show_root_full_path: true

::: client.gpus.history
    options:
      show_root_full_path: true

## Types

::: unofficial_whattomine.GPUsResponse
    options:
      heading_level: 3

::: unofficial_whattomine.GPU
    options:
      heading_level: 3
