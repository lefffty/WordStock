from pydantic_settings import BaseSettings, SettingsConfigDict

from .utils import resource_path


class Settings(BaseSettings):
    DATABASE_URI: str
    EXPORT_DIR: str

    model_config = SettingsConfigDict(
        env_file=resource_path(".env"), env_file_encoding="utf-8", extra="ignore"
    )


settings = Settings()
