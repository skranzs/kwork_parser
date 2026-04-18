"""Загрузка настроек из окружения."""

from pydantic import AliasChoices, Field, HttpUrl, computed_field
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
    kwork_filter_categories: str = Field(
        default="41,38",
        validation_alias=AliasChoices(
            "KWORK_FILTER_CATEGORY_IDS",
            "KWORK_FILTER_CATEGORY_ID",
        ),
        description="Список fc через запятую, например 41,38",
    )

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

    notify_min_budget_rub: int = Field(
        default=10_000,
        alias="NOTIFY_MIN_BUDGET_RUB",
        description="Уведомления только если бюджет (верхняя оценка) >= этого значения",
    )
    big_order_budget_rub: int = Field(
        default=50_000,
        alias="BIG_ORDER_BUDGET_RUB",
        description="Порог «жирного» заказа — доп. сообщения",
    )
    big_order_extra_messages_count: int = Field(
        default=3,
        alias="BIG_ORDER_EXTRA_MESSAGES_COUNT",
        ge=0,
        le=20,
    )

    @computed_field
    @property
    def filter_category_ids(self) -> list[int]:
        parts = [p.strip() for p in self.kwork_filter_categories.split(",") if p.strip()]
        if not parts:
            return [41, 38]
        return [int(p) for p in parts]

    def projects_url_for_fc(self, filter_category_id: int) -> str:
        base = str(self.kwork_base_url).rstrip("/")
        return f"{base}/projects?fc={filter_category_id}"

    def want_view_url(self, want_id: int) -> str:
        """Публичная страница заказа на Kwork (проверено: HTTP 200)."""
        base = str(self.kwork_base_url).rstrip("/")
        return f"{base}/projects/{want_id}/view"
