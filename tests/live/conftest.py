"""Select live operations before creating a client. Share results within one run."""

from __future__ import annotations

import os
from collections.abc import AsyncIterator
from datetime import UTC, datetime
from pathlib import Path

import httpx2
import pytest
import pytest_asyncio

from unofficial_whattomine import (
    AlgorithmSetting,
    ASICsResponse,
    AsyncWhatToMine,
    CalculationRequest,
    CalculationResponse,
    CoinsResponse,
    GPUsResponse,
)

from .transport import LiveTransport

TIERS = ("free", "pro", "business")
SHARED = {
    "coins": "GET /coins",
    "asics": "GET /asics",
    "gpus": "GET /gpus",
    "calculation": "POST /calculate",
}
PLAN = pytest.StashKey[set[str]]()
TRANSPORT = pytest.StashKey[LiveTransport]()


@pytest.hookimpl(trylast=True)
def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    tier = config.getoption("tier")
    selected = set()
    prerequisites: set[str] = set()
    excluded = []
    for item in items:
        if not item.path.is_relative_to(Path(__file__).parent):
            continue
        marker = item.get_closest_marker("tier")
        if marker is None:
            raise pytest.UsageError(f"Missing subscription marker on {item.nodeid}")
        level, operation = marker.args
        if TIERS.index(level) > TIERS.index(tier):
            excluded.append(item)
            continue
        selected.add(operation)
        assert isinstance(item, pytest.Function)
        prerequisites.update(SHARED[name] for name in item.fixturenames if name in SHARED)
        if "--live" not in config.invocation_params.args:
            item.add_marker(pytest.mark.skip(reason="Pass --live explicitly to spend API quota"))
    if excluded:
        config.hook.pytest_deselected(items=excluded)
        items[:] = [item for item in items if item not in excluded]
    if not selected:
        return

    planned = selected | prerequisites
    config.stash[PLAN] = planned
    reporter = config.pluginmanager.get_plugin("terminalreporter")
    if reporter:
        reporter.write_line(f"Live plan ({tier}): at most {len(planned)} requests")
        for op in sorted(planned):
            reporter.write_line(f"  {op}" + (" (prerequisite)" if op not in selected else ""))
    if "--live" in config.invocation_params.args and not config.option.collectonly:
        if config.getoption("numprocesses", default=0) or hasattr(config, "workerinput"):
            raise pytest.UsageError("Live tests must run in a single process")
        if not os.getenv("WHATTOMINE_API_TOKEN"):
            raise pytest.UsageError("Set WHATTOMINE_API_TOKEN to run live tests")


@pytest_asyncio.fixture(scope="session", loop_scope="session")
async def client(pytestconfig: pytest.Config) -> AsyncIterator[AsyncWhatToMine]:
    if "--live" not in pytestconfig.invocation_params.args or pytestconfig.option.collectonly:
        pytest.skip("Live API access requires an explicit --live run")
    directory = None
    if pytestconfig.getoption("record"):
        directory = Path(".live") / datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
        directory.mkdir(parents=True)
    transport = LiveTransport(
        httpx2.AsyncHTTPTransport(retries=0, trust_env=False), pytestconfig.stash[PLAN], directory
    )
    pytestconfig.stash[TRANSPORT] = transport
    async with (
        httpx2.AsyncClient(transport=transport, trust_env=False) as http,
        AsyncWhatToMine(max_retries=0, http_client=http) as sdk,
    ):
        yield sdk


def pytest_terminal_summary(
    terminalreporter: pytest.TerminalReporter, config: pytest.Config
) -> None:
    transport = config.stash.get(TRANSPORT, None)
    if transport is None:
        return
    terminalreporter.write_line(f"Live requests attempted: {len(transport.attempted)}")
    for operation in sorted(transport.planned - transport.attempted):
        terminalreporter.write_line(f"  Not sent: {operation}")
    if transport.directory:
        terminalreporter.write_line(f"Recordings: {transport.directory}")


@pytest_asyncio.fixture(scope="session", loop_scope="session")
async def coins(client: AsyncWhatToMine) -> CoinsResponse:
    return await client.coins.list()


@pytest_asyncio.fixture(scope="session", loop_scope="session")
async def asics(client: AsyncWhatToMine) -> ASICsResponse:
    return await client.asics.list()


@pytest_asyncio.fixture(scope="session", loop_scope="session")
async def gpus(client: AsyncWhatToMine) -> GPUsResponse:
    return await client.gpus.list()


@pytest_asyncio.fixture(scope="session", loop_scope="session")
async def calculation(client: AsyncWhatToMine) -> CalculationResponse:
    return await client.calculations.calculate(
        request=CalculationRequest(
            settings=[
                AlgorithmSetting(
                    algorithm="sha256", power=3500, hashrate=110_000_000_000_000, fee=0.5
                ),
                AlgorithmSetting(algorithm="scrypt", power=3000, hashrate=9_500_000_000),
            ],
            cost=0.10,
            fee=1,
        )
    )
