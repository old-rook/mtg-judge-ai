from pathlib import Path

import pytest
from pydantic import ValidationError

from app.core.config import Settings


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("http://localhost:3000", ["http://localhost:3000"]),
        (
            "https://one.example, https://two.example",
            ["https://one.example", "https://two.example"],
        ),
        ("", []),
        (
            '["https://one.example", "https://two.example"]',
            ["https://one.example", "https://two.example"],
        ),
    ],
)
def test_cors_origins_from_dotenv(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, value: str, expected: list[str]
) -> None:
    monkeypatch.delenv("CORS_ORIGINS", raising=False)
    env_file = tmp_path / ".env"
    env_file.write_text(f"CORS_ORIGINS='{value}'\n", encoding="utf-8")

    assert Settings(_env_file=env_file).cors_origins == expected


def test_cors_origins_from_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CORS_ORIGINS", "https://one.example, https://two.example")

    assert Settings(_env_file=None).cors_origins == ["https://one.example", "https://two.example"]


def test_invalid_json_cors_origins_fails_validation(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CORS_ORIGINS", '["https://example.com"')

    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_settings_defaults_are_valid() -> None:
    settings = Settings(_env_file=None)

    assert settings.app_env == "development"
    assert settings.api_v1_prefix == "/api/v1"
    assert settings.cors_origins == ["http://localhost:3000"]


def test_settings_parse_comma_separated_cors_origins() -> None:
    settings = Settings(CORS_ORIGINS="https://example.com, https://app.example.com")

    assert settings.cors_origins == [
        "https://example.com",
        "https://app.example.com",
    ]


def test_invalid_api_prefix_is_rejected() -> None:
    try:
        Settings(API_V1_PREFIX="api/v1/")
    except ValueError:
        return
    raise AssertionError("Settings accepted an invalid API_V1_PREFIX")
