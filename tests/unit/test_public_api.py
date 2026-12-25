import inspect
from typing import Any, get_type_hints

import httpx2
import pytest

import unofficial_whattomine
from unofficial_whattomine import AsyncWhatToMine, WhatToMine, exceptions


def test_exception_namespace() -> None:
    for name in exceptions.__all__:
        assert not hasattr(unofficial_whattomine, name)
        assert issubclass(getattr(exceptions, name), exceptions.WhatToMineError)
    assert issubclass(exceptions.TimeoutError, exceptions.TransportError)
    for error in (
        exceptions.AuthenticationError,
        exceptions.SubscriptionRequiredError,
        exceptions.RateLimitExceededError,
    ):
        assert issubclass(error, exceptions.APIError)


def methods(resource: object) -> dict[str, Any]:
    return {
        name: fn
        for name, fn in inspect.getmembers(resource, inspect.ismethod)
        if not name.startswith("_")
    }


async def test_async_resource_parity() -> None:
    with WhatToMine(api_token="test") as sync:
        async with AsyncWhatToMine(api_token="test") as asynchronous:
            names = {name for name in vars(sync) if not name.startswith("_")}
            assert names == {name for name in vars(asynchronous) if not name.startswith("_")}
            assert names == {
                "algorithms",
                "asics",
                "calculations",
                "coins",
                "custom_asics",
                "custom_gpus",
                "gpus",
                "nicehash",
            }
            for name in names:
                left = methods(getattr(sync, name))
                right = methods(getattr(asynchronous, name))
                assert left.keys() == right.keys()
                for key, fn in left.items():
                    assert not inspect.iscoroutinefunction(fn)
                    assert inspect.iscoroutinefunction(right[key])
                    assert inspect.signature(fn) == inspect.signature(right[key])
                    assert get_type_hints(fn) == get_type_hints(right[key])


async def test_async_mismatched_transports() -> None:
    with httpx2.Client() as sync, pytest.raises(exceptions.ConfigurationError, match="AsyncClient"):
        AsyncWhatToMine(api_token="test", http_client=sync)  # type: ignore[arg-type]
    async with httpx2.AsyncClient() as asynchronous:
        with pytest.raises(exceptions.ConfigurationError, match=r"httpx2\.Client"):
            WhatToMine(api_token="test", http_client=asynchronous)  # type: ignore[arg-type]
