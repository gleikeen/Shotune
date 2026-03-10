from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    scoring_mode: str = Field(default="auto", alias="SHOTUNE_SCORING_MODE")
    model_base_url: str | None = Field(default=None, alias="SHOTUNE_MODEL_BASE_URL")
    model_api_key: str | None = Field(default=None, alias="SHOTUNE_MODEL_API_KEY")
    model_name: str | None = Field(default=None, alias="SHOTUNE_MODEL_NAME")
    data_dir: Path = Field(default=Path(__file__).resolve().parents[2] / "data", alias="SHOTUNE_DATA_DIR")
    request_timeout_ms: int = Field(default=800, alias="SHOTUNE_REQUEST_TIMEOUT_MS")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )

    @property
    def templates_path(self) -> Path:
        return self.data_dir / "templates" / "templates.json"

    @property
    def logs_dir(self) -> Path:
        return self.data_dir / "logs"

    @property
    def remote_ready(self) -> bool:
        return bool(self.model_base_url and self.model_api_key and self.model_name)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
