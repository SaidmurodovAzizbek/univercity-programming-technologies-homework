from enum import StrEnum

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

from bookhub.core.singleton import SingletonMeta


class Environment(StrEnum):
    DEVELOPMENT = "development"
    TESTING = "testing"
    PRODUCTION = "production"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="BOOKHUB_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "BookHub"
    app_version: str = "0.1.0"
    environment: Environment = Environment.DEVELOPMENT
    debug: bool = False
    api_prefix: str = "/api/v1"

    smtp_host: str = "localhost"
    smtp_port: int = 25
    mail_sender: str = "no-reply@bookhub.uz"
    sms_sender: str = "BookHub"
    push_app_id: str = "bookhub"
    notification_encryption_key: SecretStr | None = None
    database_url: str = "sqlite:///./bookhub.db"
    database_echo: bool = False
    redis_url: str | None = None


class ConfigManager(metaclass=SingletonMeta):
    def __init__(self) -> None:
        self._settings = Settings()

    @property
    def settings(self) -> Settings:
        return self._settings

    def reload(self) -> Settings:
        self._settings = Settings()
        return self._settings


def get_settings() -> Settings:
    return ConfigManager().settings
