import pytest

from tests.unit.support import MockAPI


@pytest.fixture
def api() -> MockAPI:
    return MockAPI()
