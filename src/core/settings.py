from pydantic_settings import BaseSettings, SettingsConfigDict

from .utils import resource_path


class Settings(BaseSettings):
    DATABASE_URI: str
    EXPORT_DIR: str
    IP: str
    PORT: str

    model_config = SettingsConfigDict(
        env_file=resource_path(".env"), env_file_encoding="utf-8", extra="ignore"
    )

    @property
    def base_url(self):
        return "http://{}:{}".format(self.IP, self.PORT)


settings = Settings()
