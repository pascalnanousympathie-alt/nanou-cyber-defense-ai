import os
from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="NANOU_", extra="ignore")

    data_dir: Path = Field(default=Path("~/.local/share/nanou-cyber-defense-ai").expanduser())
    http_timeout_seconds: float = Field(default=15.0, gt=0, le=60)
    database_url: SecretStr | None = None
    runtime_database_url: SecretStr | None = None
    audit_hmac_key: SecretStr | None = Field(default=None, min_length=64, max_length=128)
    bootstrap_token: SecretStr | None = None
    google_client_id: str | None = Field(default=None, min_length=10, max_length=512)
    password_reset_base_url: str | None = Field(default=None, max_length=512)
    password_reset_token_ttl_minutes: int = Field(default=30, ge=5, le=60)
    smtp_host: str | None = Field(default=None, min_length=1, max_length=255)
    smtp_port: int = Field(default=587, ge=1, le=65535)
    smtp_username: str | None = Field(default=None, max_length=320)
    smtp_password: SecretStr | None = None
    smtp_from: str | None = Field(default=None, max_length=320)
    smtp_use_ssl: bool = False
    session_cookie_name: str = Field(default="nanou_session", min_length=8, max_length=40)
    session_ttl_hours: int = Field(default=12, ge=1, le=168)
    auth_attempts_per_window: int = Field(default=10, ge=3, le=50)
    auth_rate_window_seconds: int = Field(default=900, ge=60, le=3600)
    api_key_requests_per_minute: int = Field(default=60, ge=10, le=600)
    assistant_requests_per_minute: int = Field(default=30, ge=5, le=120)
    attack_simulations_per_hour: int = Field(default=8, ge=1, le=30)
    attack_scope_creations_per_day: int = Field(default=20, ge=1, le=100)
    ai_api_key: SecretStr | None = None
    ai_model: str = Field(default="gpt-6.2-astra", min_length=1, max_length=80)
    malware_model_path: Path | None = None
    malware_model_sha256: str | None = Field(default=None, pattern=r"^[a-fA-F0-9]{64}$")
    malware_model_dataset_id: str | None = Field(default=None, max_length=80)
    malware_model_threshold: float = Field(default=0.5, ge=0, le=1)

    @property
    def effective_database_url(self) -> SecretStr | None:
        """Use a dedicated runtime role on hosting; never fall back to an owner credential there."""
        runtime_url = self.runtime_database_url
        if runtime_url is not None and runtime_url.get_secret_value().strip():
            return runtime_url

        if os.getenv("VERCEL") or os.getenv("AWS_LAMBDA_FUNCTION_NAME"):
            return None

        legacy_url = self.database_url
        if legacy_url is not None and legacy_url.get_secret_value().strip():
            return legacy_url
        return None


settings = Settings()
