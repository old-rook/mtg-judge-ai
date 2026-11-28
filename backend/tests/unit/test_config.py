import os
import subprocess
import sys
from pathlib import Path

import pytest
from pydantic import ValidationError

from app.core.config import Settings


@pytest.fixture(autouse=True)
def clear_settings_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in (
        "APP_ENV",
        "LOG_LEVEL",
        "API_V1_PREFIX",
        "CORS_ORIGINS",
        "RULES_DISCOVERY_URL",
        "RULES_ACTIVE_VERSION",
        "RULES_REFRESH_INTERVAL_HOURS",
    ):
        monkeypatch.delenv(name, raising=False)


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


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("APP_ENV", ""),
        ("APP_ENV", "development\nproduction"),
        ("LOG_LEVEL", ""),
        ("LOG_LEVEL", "verbose"),
        ("API_V1_PREFIX", ""),
        ("API_V1_PREFIX", "/"),
        ("API_V1_PREFIX", "api/v1/"),
        ("API_V1_PREFIX", "/api//v1"),
        ("API_V1_PREFIX", "/api/../v1"),
        ("API_V1_PREFIX", "/api/v1?query=1"),
        ("CORS_ORIGINS", "*"),
        ("CORS_ORIGINS", "https://example.com/path"),
        ("CORS_ORIGINS", "https://example.com/"),
        ("CORS_ORIGINS", "https://example.com?"),
        ("CORS_ORIGINS", "https://example.com#"),
        ("CORS_ORIGINS", "https://example.com:99999"),
        ("CORS_ORIGINS", "https://example.com,"),
    ],
)
def test_invalid_settings_are_rejected(
    monkeypatch: pytest.MonkeyPatch, name: str, value: str
) -> None:
    monkeypatch.setenv(name, value)

    with pytest.raises(ValidationError) as exc_info:
        Settings(_env_file=None)

    assert name.lower() in str(exc_info.value)


def test_origins_are_normalized_and_log_level_is_case_insensitive(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("CORS_ORIGINS", "HTTP://LOCALHOST:80,https://example.com:443")
    monkeypatch.setenv("LOG_LEVEL", " debug ")

    settings = Settings(_env_file=None)

    assert settings.cors_origins == ["http://localhost", "https://example.com"]
    assert settings.log_level == "DEBUG"


def test_origin_with_credentials_is_rejected_without_exposing_input(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("CORS_ORIGINS", "https://user:example-secret@example.com")

    with pytest.raises(ValidationError) as exc_info:
        Settings(_env_file=None)

    assert "example-secret" not in str(exc_info.value)


def test_environment_overrides_dotenv(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text("LOG_LEVEL=WARNING\n", encoding="utf-8")
    monkeypatch.setenv("LOG_LEVEL", "ERROR")

    assert Settings(_env_file=env_file).log_level == "ERROR"


def test_example_env_contains_valid_skeleton_settings() -> None:
    example = Path(__file__).resolve().parents[2] / ".env.example"

    assert Settings(_env_file=example).cors_origins == ["http://localhost:3000"]


def test_invalid_settings_fail_during_app_import(tmp_path: Path) -> None:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(Path(__file__).resolve().parents[2])
    env["LOG_LEVEL"] = "invalid"

    result = subprocess.run(
        [sys.executable, "-c", "import app.main"],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode != 0
    assert "log_level" in result.stderr
    assert "LOG_LEVEL must be" in result.stderr
