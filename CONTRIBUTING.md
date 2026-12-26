# Contributing to unofficial-whattomine

Use Python 3.11 or newer and [uv](https://docs.astral.sh/uv/).
Report vulnerabilities using [the security policy](SECURITY.md).

## Local development

```sh
uv sync --locked --group test --group codegen
uv run --locked --group test pytest
```

The default suite needs no credentials, Docker or API submodule. Never put
a real API token into a fixture, issue or pull request.

Edit clients and resources in `src/unofficial_whattomine/_async/`. Write
mirrored tests as `async def test_async_<behavior>` in `tests/unit/_async/`
or `tests/integration/_async/`. Keep shared and execution-specific tests
outside these directories. Regenerate all `_sync/` directories together.

```sh
uv run --locked --group codegen python tools/generate_sync.py
uv run --locked --group codegen python tools/generate_sync.py --check
uv run --locked ruff check src tools tests
uv run --locked ruff format --check src tools tests
uv run --locked --group test mypy src tests
uv run --locked --group test pytest tests/unit --cov
uv build --no-sources
```

Include generated files with their source changes. Add a regression test for
bug fixes and update the README and changelog for public API changes.

## Integration tests

Use Docker Compose and the pinned contract for request or response changes.
Run the tests serially against a dedicated mock. Stop it even if a test fails.

```sh
git submodule update --init --recursive
uv run --locked python tools/mock_server.py start
uv run --locked --group test pytest tests/integration
uv run --locked python tools/mock_server.py stop
```

See [the README](README.md#integration-tests) for alternate ports and
[the release guide](design/releasing.md) for maintainer instructions.

## Live smoke tests

These manual tests call the real API using the async client. They stay out
of CI and the default test run. Preview the operations and maximum request
count without a token or network access to WhatToMine.

```sh
uv run --locked --group test pytest tests/live --tier business --collect-only
uv run --locked --group test pytest tests/live/resource/test_gpus.py --tier pro --collect-only
```

| Tier | Operations | Maximum requests per full run |
| --- | --- | ---: |
| `free` (default) | Catalogs, custom hardware, GET and POST calculations | 8 |
| `pro` | Free plus GPU and ASIC revenue history | 10 |
| `business` | Pro plus coin and NiceHash statistics history | 12 |

Set `WHATTOMINE_API_TOKEN` in your shell using a secret manager. Choose a
tier your subscription supports and pass `--live` explicitly to spend quota.
The tier only selects tests. An unexpected subscription rejection fails the run.

```sh
uv run --locked --group test pytest tests/live --live --tier free -rs
```

Run serially. Each operation gets one attempt, including timeouts, with
retries disabled. History tests reuse session-scoped catalog or calculation
results to obtain IDs. Selecting just GPU history still costs up to two
requests. NiceHash history skips if the calculation has no NICEHASH result.
Starting pytest again resets the budget.

Add `--record` to save response metadata and successful public JSON bodies
under the ignored `.live/<UTC timestamp>/` directory. Recording happens before
SDK validation and makes no extra requests. Only quota headers are saved.
Custom hardware, error and invalid JSON responses get metadata only. Treat
all recordings as private and review them before sharing.

## Preview documentation

Run these commands from the checkout root. The docs dependency group is
separate from the client and test dependencies.

```sh
uv run --locked --group docs zensical serve
uv run --locked --group docs zensical build --clean --strict
```

The preview runs at <http://localhost:8000/>. Stop it with Ctrl+C before
running a clean build. Commit the Markdown in `docs/`, `zensical.toml` and
any documentation helpers. The generated `site/` and build cache are ignored.

Write tutorials and examples in Markdown. Give each resource one page with
Sync and Async tabs. Embed methods as `::: client.coins.list` and models as
`::: unofficial_whattomine.Coin`. The method reference uses the generated sync
signature shared by both clients. Edit the original async docstrings and run
the generator before rebuilding.

The aliases in `tools/reference/client.py` provide public resource names to
mkdocstrings. The Griffe extension in `tools/reference/public_api.py` resolves
public type names, inherited fields and client defaults during the docs build.
Keep developer design records outside the published documentation tree.

## GitHub Pages

In the repository's **Settings → Pages**, select **GitHub Actions** as
the source under **Build and deployment**. The [Documentation workflow](.github/workflows/docs.yml)
runs a strict build on pull requests. Pushes to `main` and manual runs
on `main` also deploy the generated `site/` directory to
[GitHub Pages](https://archerpergande.github.io/whattomine-sdk-python/).
Changes to SDK docstrings can change the reference, so the workflow runs
even when no Markdown files changed.
