"""Константы приложения (без «магических чисел» в сервисах)."""

# Парсинг HTML
STATE_DATA_MARKER: str = "window.stateData="

# HTTP
DEFAULT_TIMEOUT_SEC: float = 45.0
MAX_REDIRECTS: int = 5

# Тексты уведомлений
MSG_NEW_WANT_HEADER: str = "Новый заказ на бирже Kwork"
MSG_FIELD_TITLE: str = "Название"
MSG_FIELD_BUDGET: str = "Бюджет"
MSG_FIELD_LINK: str = "Ссылка"
MSG_LINK_ANCHOR_TEXT: str = "Открыть заказ"
MSG_FIELD_DESCRIPTION: str = "Описание"
MSG_TRUNCATE_DESC: int = 600

# Доп. сообщения для крупного заказа (HTML, как у основного сообщения)
MSG_BIG_ORDER_ALERT: str = "<b>Жирный заказ!!!</b>"

# User-Agent pool (ротация снижает однообразие запросов)
USER_AGENTS: tuple[str, ...] = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:123.0) Gecko/20100101 Firefox/123.0",
)

ACCEPT_LANGUAGE: str = "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7"
ACCEPT_HEADER: str = (
    "text/html,application/xhtml+xml,application/xml;q=0.9,"
    "image/avif,image/webp,image/apng,*/*;q=0.8"
)
