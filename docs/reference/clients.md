# Clients

Import both clients from `unofficial_whattomine`. They expose the same
resources and return the same [response models](responses.md).
See [configuration](../guides/configuration.md) for timeout, retry and
connection ownership examples.

## Resource directory

| Resource | Operations |
| --- | --- |
| [`client.algorithms`](algorithms.md) | Look up algorithm identifiers |
| [`client.coins`](coins.md) | List coins and read network statistics |
| [`client.calculations`](calculations.md) | Estimate profitability from numeric or shorthand inputs |
| [`client.gpus`](gpus.md) and [`client.asics`](asics.md) | Browse stock hardware and read daily revenue |
| [`client.custom_gpus`](custom-gpus.md) and [`client.custom_asics`](custom-asics.md) | Read saved device settings |
| [`client.nicehash`](nicehash.md) | Read daily speed and price |

::: unofficial_whattomine.WhatToMine
    options:
      merge_init_into_class: true
      show_docstring_attributes: false
      members: [close]

::: unofficial_whattomine.AsyncWhatToMine
    options:
      merge_init_into_class: true
      show_docstring_attributes: false
      members: [aclose]
