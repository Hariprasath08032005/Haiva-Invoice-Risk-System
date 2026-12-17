"""Application settings loaded securely from environment variables."""

from functools import lru_cache
from typing import Literal, Optional

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Backend configuration settings. Never log or expose secret values."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = "development"
    app_port: int = 8000
    auth_mode: Literal["demo", "jwt"] = "demo"
    haiva_include_raw_response: bool = False
    haiva_rate_limit_requests: int = 30
    haiva_rate_limit_window_seconds: int = 60

    @model_validator(mode="after")
    def validate_production_auth(self) -> "Settings":
        if self.app_env.lower() == "production" and self.auth_mode == "demo":
            raise ValueError(
                "AUTH_MODE='demo' is not allowed when APP_ENV='production'."
            )
        return self
    database_url: str = (
        "postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/invoice_risk_db"
    )

    # Haiva Enterprise AI Platform (configured in backend/.env)
    haiva_api_base_url: Optional[str] = None
    haiva_session_endpoint: str = "/sessions"
    haiva_chat_endpoint: str = "/chat"
    haiva_api_key: Optional[str] = None
    haiva_p_key: Optional[str] = None

    # Haiva Agent IDs (to be populated once confirmed in Haiva workspace)
    haiva_invoice_agent_id: Optional[str] = None
    haiva_supplier_agent_id: Optional[str] = None
    haiva_coordinator_agent_id: Optional[str] = None

    # Haiva Session Query Parameters (from Haiva API Endpoint console)
    haiva_agent_version: Optional[str] = None
    haiva_agent_platform: Optional[str] = None
    haiva_environment: Optional[str] = None
    haiva_org_id: Optional[str] = None
    haiva_workspace_id: Optional[str] = None


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()
