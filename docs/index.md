# WhatToMine for Python

Use Python to explore mining hardware, compare profitability, and track how
revenue changes over time. This independent client supports all 12 operations
in the WhatToMine v1 API.

[Make your first request](quickstart.md){ .md-button .md-button--primary }
[Browse the clients](reference/clients.md){ .md-button }

## Start with a question

<div class="grid cards" markdown>

-   **Which algorithm should I use?**

    ---

    Look up the identifier to send with a calculation, then check the
    hashrate and power reported for a device.

    [Find an algorithm](reference/algorithms.md)

-   **What could my hardware earn?**

    ---

    Set your electricity price and pool fees, then rank results by
    estimated profit over the last 24 hours.

    [Compare profitability](guides/profitability.md)

-   **How has revenue changed?**

    ---

    Follow a coin over time or see which coin had the highest daily
    revenue for a particular GPU or ASIC.

    [Read historical data](guides/history.md)

-   **How many requests do I have left?**

    ---

    Read the quota attached to a result and handle monthly limits
    without retrying a rejected request.

    [Handle quotas and errors](guides/errors.md)

</div>

## One interface for both clients

Choose **Sync** for ordinary scripts or **Async** for an asyncio application.
Each resource page shows both ways to call the same methods. The parameters
and return types are shared.

=== "Sync"

    ```python
    from unofficial_whattomine import WhatToMine

    with WhatToMine() as client:
        response = client.coins.list()
        print(len(response.data), "active coins")
    ```

=== "Async"

    ```python
    import asyncio

    from unofficial_whattomine import AsyncWhatToMine


    async def main() -> None:
        async with AsyncWhatToMine() as client:
            response = await client.coins.list()
            print(len(response.data), "active coins")


    asyncio.run(main())
    ```

Set [your API token](quickstart.md#authentication) before running either example.
The Python package is independently maintained and unaffiliated with WhatToMine.
See the [service documentation](https://whattomine.com/api-docs) for subscription details.
