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
[the release guide](docs/releasing.md) for maintainer instructions.
