"""Command-line options for manual verification against WhatToMine."""

import pytest


def pytest_addoption(parser: pytest.Parser) -> None:
    group = parser.getgroup("WhatToMine live API")
    group.addoption("--live", action="store_true", help="Spend quota on selected live tests")
    group.addoption(
        "--tier",
        choices=("free", "pro", "business"),
        default="free",
        help="Highest subscription tier to exercise (default free)",
    )
    group.addoption("--record", action="store_true", help="Save live response recordings in .live/")
