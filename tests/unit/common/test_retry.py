import httpx2
import pytest

from unofficial_whattomine._common.retry import retry_delay


@pytest.mark.parametrize(
    ("status", "expected"),
    [(502, True), (503, True), (504, True), (429, False), (500, False), (200, False)],
)
def test_retry_policy(status: int, expected: bool) -> None:
    response = httpx2.Response(status)
    assert (retry_delay("GET", 0, 1, response) is not None) is expected
    assert retry_delay("POST", 0, 1, response) is None
    assert retry_delay("GET", 1, 1, response) is None


@pytest.mark.parametrize(
    "failure", [httpx2.ConnectError, httpx2.ReadTimeout, httpx2.ConnectTimeout]
)
def test_transport_backoff(failure: type[httpx2.HTTPError]) -> None:
    for attempt in range(3):
        delay = retry_delay("GET", attempt, 3, failure("error"))
        assert delay is not None and 0 <= delay <= 0.25 * 2**attempt


def test_write_timeout_is_not_replayed() -> None:
    assert retry_delay("GET", 0, 1, httpx2.WriteTimeout("timeout")) is None


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("10", 10),
        ("11", None),
        ("Thu, 01 Jan 1970 00:00:05 GMT", 4),
        ("Thu, 01 Jan 1970 00:00:00 GMT", 0.25),
        ("invalid", 0.25),
    ],
)
def test_retry_after(monkeypatch: pytest.MonkeyPatch, value: str, expected: float | None) -> None:
    monkeypatch.setattr("unofficial_whattomine._common.retry.time.time", lambda: 1)
    monkeypatch.setattr(
        "unofficial_whattomine._common.retry.random.uniform", lambda low, high: high
    )
    response = httpx2.Response(503, headers={"Retry-After": value})
    assert retry_delay("GET", 0, 1, response) == expected
