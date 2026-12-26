# Publishing unofficial-whattomine

The [publish workflow](../.github/workflows/publish.yml) runs the full
[CI workflow](../.github/workflows/ci.yml), builds both distributions, checks
their metadata and installs each archive in isolation. The upload jobs receive
the verified artifacts. Only those jobs can request an OIDC identity.

| Event | Destination | GitHub environment |
| --- | --- | --- |
| Branch push or pull request | Checks only | None |
| Manual run of Publish Python package | TestPyPI | `testpypi` |
| Published GitHub release, including a prerelease | PyPI | `pypi` |

## One-time setup

1. Enable Actions and private vulnerability reporting in the repository.
2. Create the GitHub environments `testpypi` and `pypi`. Limit TestPyPI
   deployments to the main branch and PyPI deployments to release tags
   matching `v*`. Configure a required reviewer for production if available.
3. Configure a [pending trusted publisher](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/)
   on [TestPyPI](https://test.pypi.org/manage/account/publishing/) and
   [PyPI](https://pypi.org/manage/account/publishing/). Use separate accounts
   on the two indexes. Enter the corresponding environment in each form.

| Field | Value |
| --- | --- |
| Project | `unofficial-whattomine` |
| GitHub owner | `archerpergande` |
| Repository | `whattomine-sdk-python` |
| Workflow filename | `publish.yml` |
| Environment on TestPyPI | `testpypi` |
| Environment on PyPI | `pypi` |

The [publishing action](https://github.com/pypa/gh-action-pypi-publish)
uses short-lived credentials. Keep API tokens out of this workflow.
If the repository is renamed, update both publisher registrations, package
metadata and documentation links before publishing.

## Versioning

Match the package major version to the WhatToMine API major version.
Start at `1.0.0` for API v1 and reserve `2.0.0` for API v2.
Increment the minor version for backward-compatible features and the patch
version for fixes. Preserve public interfaces throughout the `1.x.x` series.
The contract submodule has its own release cycle.

## Release checklist

1. Review the [changelog](../CHANGELOG.md), replace the unreleased heading
   with the release date, and set the version in [pyproject.toml](../pyproject.toml).
   Run `uv lock` and the [contributor checks](../CONTRIBUTING.md).
2. Merge the reviewed changes. Run **Publish Python package** manually on
   main to rehearse on TestPyPI. Each index requires a fresh version for
   changed distributions. Use a prerelease version for repeated rehearsals.
3. Verify the TestPyPI installation in a fresh environment. Install dependencies
   from PyPI and fetch only the client from TestPyPI. For version 1.0.0 on Linux:

   ```sh
   uv venv .venv-release --python 3.14
   uv pip install --python .venv-release/bin/python "httpx2>=2.12,<3" "pydantic>=2.12,<3"
   uv pip install --python .venv-release/bin/python --no-deps --index-url https://test.pypi.org/simple/ unofficial-whattomine==1.0.0
   .venv-release/bin/python -I tools/check_distribution.py
   ```

4. Publish a GitHub release from the reviewed commit with a tag matching
   `v<version>`, for example `v1.0.0`. Publishing a GitHub prerelease also
   targets production PyPI. A draft release or a tag push alone does not.
5. Review the workflow results and the files listed on PyPI. Verify a clean
   installation from PyPI. Keep live API checks separate from release automation.
