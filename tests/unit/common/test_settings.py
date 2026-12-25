import pytest

from unofficial_whattomine._common.settings import create_settings
from unofficial_whattomine.exceptions import ConfigurationError


def test_settings_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("WHATTOMINE_API_TOKEN", "env-secret")
    settings = create_settings()
    assert settings.api_token == "env-secret"
    assert "env-secret" not in repr(settings)
    assert settings.timeout == 10
    assert settings.max_retries == 0
    assert settings.base_url == "https://whattomine.com/api/v1"
    assert create_settings("explicit").api_token == "explicit"


def test_missing_token(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("WHATTOMINE_API_TOKEN", raising=False)
    with pytest.raises(ConfigurationError, match="WHATTOMINE_API_TOKEN"):
        create_settings()


@pytest.mark.parametrize("token", ["", "white space", "a\nb", "\x00", "caf\u00e9"])
def test_bad_token(monkeypatch: pytest.MonkeyPatch, token: str) -> None:
    monkeypatch.setenv("WHATTOMINE_API_TOKEN", "fallback")
    with pytest.raises(ConfigurationError, match="api_token"):
        create_settings(token)


@pytest.mark.parametrize("timeout", [True, 0, -1, float("nan"), float("inf")])
def test_bad_timeout(timeout: float) -> None:
    with pytest.raises(ConfigurationError, match="timeout"):
        create_settings("test", timeout=timeout)


@pytest.mark.parametrize("retries", [-1, 4, True])
def test_bad_retries(retries: int) -> None:
    with pytest.raises(ConfigurationError, match="max_retries"):
        create_settings("test", max_retries=retries)
