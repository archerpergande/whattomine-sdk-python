# Contributing to unofficial-whattomine

Use Python 3.11 or newer and [uv](https://docs.astral.sh/uv/).
Report vulnerabilities using [the security policy](SECURITY.md).

## Local development

Run these commands from the repository root. To install a checkout with pip,
run `python -m pip install .`. The contract submodule is only needed for
integration tests.

```sh
uv sync --locked --group test --group codegen
uv run --locked --group test pytest
```

The default suite needs no credentials, Docker or API submodule. Never put
a real API token into a fixture, issue or pull request.

Edit the client, backend and resources in `src/unofficial_whattomine/_async/`.
Both clients share the models in `_types/`, helpers in `_common/` and public
exceptions. [The generator](tools/generate_sync.py) produces the synchronous
client and mirrored tests. Regenerate all `_sync/` directories together.
The `--check` flag checks for drift without writing files. CI runs this check
on Python 3.14.

```sh
uv run --locked --group codegen python tools/generate_sync.py
uv run --locked --group codegen python tools/generate_sync.py --check
uv run --locked ruff check src tools tests
uv run --locked ruff format --check src tools tests
uv run --locked --group test mypy src tests
uv run --locked --group test pytest tests/unit --cov
uv build --no-sources
```

If you delete a source module, review and remove its reported orphan in
`_sync/`. Include generated files with their source changes. Add a regression test for
bug fixes and update the README and changelog for public API changes.

## Unit tests

Write equivalent client tests in `tests/unit/_async/` as top-level functions
named `test_async_<behavior>`. The same generator produces `test_<behavior>`
in `tests/unit/_sync/`. For example, `test_async_list_coins` becomes
`test_list_coins`. Run either directory directly with pytest during development.

Keep shared validation tests, public API checks and async-only behavior such
as cancellation outside both trees. Tests use local payloads and
`httpx2.MockTransport` and require no credentials, API submodule or Docker.

## Integration tests

Pytest runs unit tests by default. To exercise both clients over HTTP against
the [pinned API mock](https://github.com/archerpergande/whattomine-api/tree/c220df362361cbfe5c713a77bb37efeea3f51a61),
start Docker and run these commands from the repository root. Stop the mock
even if a test fails.

```sh
git submodule update --init --recursive
uv run --locked python tools/mock_server.py start
uv run --locked python tools/mock_server.py status
uv run --locked --group test pytest tests/integration
uv run --locked python tools/mock_server.py stop
```

The helper uses the Compose project `unofficial-whattomine-integration` with strict
validation and optional stubs. It waits for readiness and writes
`WHATTOMINE_MOCK_URL=http://127.0.0.1:14012` to the ignored `.env.test`.
Use `start --port 14013` to choose another port. The stop command removes
the generated file. A process-level `WHATTOMINE_MOCK_URL` takes precedence
and can point to an existing dedicated mock at its origin without a path.
Pytest checks `/_mock/health` and exits with an error if the server is unavailable.

Run tests serially against a dedicated mock. Write mirrored cases under
`tests/integration/_async/` and regenerate with the same command as unit tests.
Use the `mock_server` fixture to register one-use responses for specific requests.
Each test cleans up only its own registrations.

The suite exercises all 12 operations. Strict validation in v1.0.0 rejects
dynamic algorithm keys on `GET /calculate` with HTTP 400. Integration tests
cover the declared `cost` and `fee` parameters and structured POST bodies.
Unit tests verify dynamic key serialization. The live suite exercises these
keys against WhatToMine.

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

To check just the GPU catalog and revenue history, run the resource module.

```sh
uv run --locked --group test pytest tests/live/resource/test_gpus.py --live --tier pro -rs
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

## Publishing

See the [release guide](design/releasing.md) for the release checklist and publisher setup.
