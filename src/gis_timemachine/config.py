from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

from gis_timemachine.paths import data_dir


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="GIS_", env_file=".env", extra="ignore")

    host: str = "127.0.0.1"
    port: int = 8765
    open_browser: bool = True
    spatialite_mod_path: str | None = None

    @property
    def db_path(self) -> Path:
        return data_dir() / "app.db"

    @property
    def database_url(self) -> str:
        return f"sqlite:///{self.db_path}"


@lru_cache
def get_settings() -> Settings:
    return Settings()
