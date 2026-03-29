from app.core.settings import Settings


def test_settings_default_api_prefix() -> None:
    settings = Settings()
    assert settings.API_PREFIX == "/api"


def test_settings_does_not_expose_lowercase_api_prefix() -> None:
    settings = Settings()
    assert not hasattr(settings, "api_prefix")
