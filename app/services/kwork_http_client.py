"""HTTP-клиент для загрузки HTML биржи (случайные задержки и заголовки)."""

import asyncio
import logging
import random
from typing import Final

import httpx

from app.core import constants
from app.core.config import AppConfig

logger = logging.getLogger(__name__)


class KworkHttpClient:
    """Загрузка страницы проектов с «человеческими» паузами."""

    def __init__(self, client: httpx.AsyncClient, config: AppConfig) -> None:
        self._client = client
        self._config = config

    async def fetch_projects_html(self, filter_category_id: int) -> str:
        """GET списка проектов; перед запросом — случайная пауза."""
        jitter = random.uniform(
            self._config.request_jitter_min_sec,
            self._config.request_jitter_max_sec,
        )
        await asyncio.sleep(jitter)

        headers = self._build_headers()
        url = self._config.projects_url_for_fc(filter_category_id)
        logger.debug("HTTP GET %s (jitter=%.2fs)", url, jitter)
        response = await self._client.get(
            url,
            headers=headers,
            follow_redirects=True,
        )
        response.raise_for_status()
        return response.text

    def _build_headers(self) -> dict[str, str]:
        ua: Final[str] = random.choice(constants.USER_AGENTS)
        return {
            "User-Agent": ua,
            "Accept": constants.ACCEPT_HEADER,
            "Accept-Language": constants.ACCEPT_LANGUAGE,
            "Cache-Control": "no-cache",
            "Pragma": "no-cache",
            "Upgrade-Insecure-Requests": "1",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "none",
            "Sec-Fetch-User": "?1",
            "DNT": "1",
        }
