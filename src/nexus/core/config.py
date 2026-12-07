from functools import lru_cache
from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        populate_by_name=True,
    )

    app_name: str = "NEXUS"
    environment: str = Field(default="development", alias="NEXUS_ENV")
    log_level: str = Field(default="INFO", alias="NEXUS_LOG_LEVEL")
    workspace_root: Path = Field(default=Path("./workspaces"), alias="NEXUS_WORKSPACE_ROOT")
    max_scan_files: int = Field(
        default=20_000,
        ge=1,
        le=200_000,
        alias="NEXUS_MAX_SCAN_FILES",
    )
    max_file_bytes: int = Field(
        default=2_000_000,
        ge=1_024,
        le=20_000_000,
        alias="NEXUS_MAX_FILE_BYTES",
    )
    deepseek_api_key: SecretStr | None = Field(default=None, alias="DEEPSEEK_API_KEY")
    deepseek_base_url: str = Field(
        default="https://api.deepseek.com",
        alias="DEEPSEEK_BASE_URL",
    )
    deepseek_model_fast: str = Field(
        default="deepseek-flash",
        alias="DEEPSEEK_MODEL_FAST",
    )
    deepseek_model_reasoning: str = Field(
        default="deepseek-v4-pro",
        alias="DEEPSEEK_MODEL_REASONING",
    )
    deepseek_timeout_seconds: float = Field(
        default=90,
        gt=0,
        le=600,
        alias="DEEPSEEK_TIMEOUT_SECONDS",
    )
    deepseek_max_retries: int = Field(
        default=2,
        ge=0,
        le=10,
        alias="DEEPSEEK_MAX_RETRIES",
    )
    database_url: str = Field(
        default="postgresql+asyncpg://nexus:nexus_dev_only@localhost:5432/nexus",
        alias="DATABASE_URL",
    )
    redis_url: str = Field(default="redis://localhost:6379/0", alias="REDIS_URL")
    temporal_address: str = Field(default="localhost:7233", alias="TEMPORAL_ADDRESS")
    temporal_namespace: str = Field(default="default", alias="TEMPORAL_NAMESPACE")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    settings = Settings()
    settings.workspace_root = settings.workspace_root.expanduser().resolve()
    settings.workspace_root.mkdir(parents=True, exist_ok=True)
    return settings
