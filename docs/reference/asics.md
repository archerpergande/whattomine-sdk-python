# ASICs

Choose a stock ASIC ID for [revenue history](../guides/history.md).
A paid plan is required for history. Use [custom ASICs](custom-asics.md)
for your own saved settings.

Use an [open client](../quickstart.md#make-your-first-request) for these calls.

=== "Sync"

    ```python
    devices = client.asics.list()
    for device in devices.data:
        print(device.id, device.name)

    # Paid plan
    if devices.data:
        history = client.asics.history(devices.data[0].id)
        for day in history.data:
            print(day.date, day.coin.tag, day.revenue24_usd)
    ```

=== "Async"

    ```python
    devices = await client.asics.list()
    for device in devices.data:
        print(device.id, device.name)

    # Paid plan
    if devices.data:
        history = await client.asics.history(devices.data[0].id)
        for day in history.data:
            print(day.date, day.coin.tag, day.revenue24_usd)
    ```

::: client.asics.list
    options:
      show_root_full_path: true

::: client.asics.history
    options:
      show_root_full_path: true

## Types

::: unofficial_whattomine.ASICsResponse
    options:
      heading_level: 3

::: unofficial_whattomine.ASIC
    options:
      heading_level: 3
