import json
import re
from functools import lru_cache
from typing import Annotated
from urllib.parse import urlsplit

from pydantic import AnyHttpUrl, Field, TypeAdapter, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

http_url_adapter = TypeAdapter(AnyHttpUrl)


class Settings(BaseSettings):
    app_env: str = "development"
    log_level: str = "INFO"
    api_v1_prefix: str = "/api/v1"
    cors_origins: Annotated[list[str], NoDecode] = Field(
        default_factory=lambda: ["http://localhost:3000"]
    )
    rules_discovery_url: str = "https://magic.wizards.com/en/rules"
    rules_active_version: str | None = None
    rules_refresh_interval_hours: int = Field(default=24, ge=1, le=168)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
        hide_input_in_errors=True,
    )

    @field_validator("app_env")
    @classmethod
    def validate_app_env(cls, value: str) -> str:
        value = value.strip()
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", value):
            raise ValueError("APP_ENV must be a non-empty environment label")
        return value

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, value: str) -> str:
        value = value.strip().upper()
        if value not in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
            raise ValueError("LOG_LEVEL must be DEBUG, INFO, WARNING, ERROR, or CRITICAL")
        return value

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: object) -> object:
        if isinstance(value, str):
            if value.lstrip().startswith("["):
                return json.loads(value)
            if not value.strip():
                return []
            return [origin.strip() for origin in value.split(",")]
        return value

    @field_validator("cors_origins")
    @classmethod
    def validate_cors_origins(cls, value: list[str]) -> list[str]:
        origins = []
        for origin in value:
            if not origin or any(char.isspace() for char in origin) or "\\" in origin:
                raise ValueError("CORS_ORIGINS must contain valid HTTP(S) origins")
            try:
                parts = urlsplit(origin)
                if (
                    parts.scheme not in {"http", "https"}
                    or not parts.netloc
                    or parts.username is not None
                    or parts.password is not None
                    or parts.path
                    or parts.query
                    or parts.fragment
                    or "?" in origin
                    or "#" in origin
                ):
                    raise ValueError("invalid origin")
                url = http_url_adapter.validate_python(origin)
            except ValueError as exc:
                raise ValueError(
                    "CORS_ORIGINS must contain HTTP(S) origins without credentials, "
                    "paths, queries, or fragments"
                ) from exc
            origins.append(str(url).removesuffix("/"))
        return origins

    @field_validator("api_v1_prefix")
    @classmethod
    def validate_api_prefix(cls, value: str) -> str:
        if not re.fullmatch(r"/[A-Za-z0-9._~-]+(?:/[A-Za-z0-9._~-]+)*", value) or any(
            segment in {".", ".."} for segment in value.split("/")
        ):
            raise ValueError(
                "API_V1_PREFIX must be a non-root absolute path without a trailing slash"
            )
        return value

    @field_validator("rules_discovery_url")
    @classmethod
    def validate_rules_discovery_url(cls, value: str) -> str:
        try:
            url = http_url_adapter.validate_python(value)
        except ValueError as exc:
            raise ValueError("RULES_DISCOVERY_URL must be an HTTPS URL") from exc
        parts = urlsplit(str(url))
        if (
            str(parts.scheme).lower() != "https"
            or parts.hostname != "magic.wizards.com"
            or parts.path.rstrip("/") != "/en/rules"
            or parts.query
            or parts.fragment
        ):
            raise ValueError("RULES_DISCOVERY_URL must be https://magic.wizards.com/en/rules")
        return str(url).removesuffix("/")

    @field_validator("rules_active_version", mode="before")
    @classmethod
    def validate_rules_active_version(cls, value: object) -> str | None:
        if value is None:
            return None
        if isinstance(value, str) and not value.strip():
            return None
        if not isinstance(value, str) or not re.fullmatch(r"20\d{2}-\d{2}-\d{2}", value):
            raise ValueError("RULES_ACTIVE_VERSION must be a YYYY-MM-DD rules publication date")
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()
