"""Загрузка настроек из окружения."""

from pydantic import Field, HttpUrl
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppConfig(BaseSettings):
    """Конфигурация приложения (DI root)."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    telegram_bot_token: str = Field(..., alias="TELEGRAM_BOT_TOKEN")
    telegram_chat_id: int = Field(..., alias="TELEGRAM_CHAT_ID")

    kwork_base_url: HttpUrl = Field(
        default="https://kwork.ru",
        alias="KWORK_BASE_URL",
    )
    kwork_filter_category_id: int = Field(default=41, alias="KWORK_FILTER_CATEGORY_ID")

    poll_interval_min_sec: float = Field(default=45.0, alias="POLL_INTERVAL_MIN_SEC")
    poll_interval_max_sec: float = Field(default=180.0, alias="POLL_INTERVAL_MAX_SEC")

    request_jitter_min_sec: float = Field(default=0.5, alias="REQUEST_JITTER_MIN_SEC")
    request_jitter_max_sec: float = Field(default=4.0, alias="REQUEST_JITTER_MAX_SEC")

    read_after_fetch_max_sec: float = Field(
        default=2.0,
        alias="READ_AFTER_FETCH_MAX_SEC",
    )

    database_url: str = Field(
        default="sqlite+aiosqlite:///./data/kwork_parser.db",
        alias="DATABASE_URL",
    )

    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    @property
    def projects_url(self) -> str:
        base = str(self.kwork_base_url).rstrip("/")
        return f"{base}/projects?fc={self.kwork_filter_category_id}"
