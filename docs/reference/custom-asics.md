# Custom ASICs

Read ASIC configurations saved to the account associated with your token.
Use the [stock catalog](asics.md) when you need a device ID for historical revenue.

Use an [open client](../quickstart.md#make-your-first-request) for these calls.

=== "Sync"

    ```python
    devices = client.custom_asics.list()
    for device in devices.data:
        for setting in device.algorithms:
            print(device.name, setting.name, setting.hashrate, setting.power)
    ```

=== "Async"

    ```python
    devices = await client.custom_asics.list()
    for device in devices.data:
        for setting in device.algorithms:
            print(device.name, setting.name, setting.hashrate, setting.power)
    ```

::: client.custom_asics.list
    options:
      show_root_full_path: true

## Types

::: unofficial_whattomine.CustomASICsResponse
    options:
      heading_level: 3

::: unofficial_whattomine.CustomASIC
    options:
      heading_level: 3
