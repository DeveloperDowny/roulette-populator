"""Configuration helpers for the CLI."""

from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppConfig(BaseSettings):
    """Holds runtime configuration for the application."""

    gemini_api_key: str = Field(..., min_length=1)
    gemini_model: str = Field(default="gemini-1.5-pro", min_length=1)
    mongodb_uri: str = Field(..., min_length=1)

    model_config = SettingsConfigDict(env_prefix="", extra="ignore")


def load_config() -> AppConfig:
    """Load configuration from environment variables.

    Returns:
        AppConfig: The loaded configuration.
    """

    return AppConfig()
