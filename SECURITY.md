# Security policy

## Reporting a vulnerability

Use [GitHub private vulnerability reporting](https://github.com/archerpergande/whattomine-sdk-python/security/advisories/new)
for issues in this Python client or its release process. If the private form
is unavailable, open a public issue requesting a private contact channel.
Keep vulnerability details out of that issue.

Include the affected package and Python versions, the impact, and a minimal
reproduction using dummy data. Remove tokens, authorization headers, personal
information and account-specific response bodies. If a token has already
been exposed, revoke it through the service and replace it.

Please coordinate disclosure with the maintainer while a fix is prepared.
This project is independent of WhatToMine. Report issues in the hosted API
or your WhatToMine account directly to the service operator.

## Supported versions

During initial development, fixes target the latest release and the main
branch. Please check whether the issue still occurs on the latest version.

## Using the client safely

Keep `WHATTOMINE_API_TOKEN` out of source control and logs. Use the default
HTTPS endpoint for real accounts. The client sends the token to the configured
`base_url`, so only use a trusted endpoint. The integration suite uses a
dummy token and a dedicated mock.
