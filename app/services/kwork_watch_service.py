"""Оркестратор: опрос Kwork → новые id → Telegram."""

import asyncio
import logging
import random

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.core.config import AppConfig
from app.repositories.seen_want_repository import SeenWantRepository
from app.services.kwork_http_client import KworkHttpClient
from app.services.kwork_state_data_parser import KworkStateDataParser
from app.services.telegram_notify_service import TelegramNotifyService
from app.db.session import session_scope

logger = logging.getLogger(__name__)


class KworkWatchService:
    """Бесконечный цикл с случайным интервалом между опросами."""

    def __init__(
        self,
        config: AppConfig,
        http_client: KworkHttpClient,
        parser: KworkStateDataParser,
        session_factory: async_sessionmaker[AsyncSession],
        notifier: TelegramNotifyService,
    ) -> None:
        self._config = config
        self._http = http_client
        self._parser = parser
        self._session_factory = session_factory
        self._notifier = notifier

    async def run_forever(self) -> None:
        logger.info(
            "Старт мониторинга %s (интервал %.1f–%.1f с)",
            self._config.projects_url,
            self._config.poll_interval_min_sec,
            self._config.poll_interval_max_sec,
        )
        while True:
            try:
                await self._poll_once()
            except Exception:
                logger.exception("Ошибка итерации опроса")
            delay = random.uniform(
                self._config.poll_interval_min_sec,
                self._config.poll_interval_max_sec,
            )
            logger.info("Следующий опрос через %.0f с (диапазон %.0f–%.0f с)", delay, self._config.poll_interval_min_sec, self._config.poll_interval_max_sec)
            await asyncio.sleep(delay)

    async def _poll_once(self) -> None:
        logger.info("Запрос к бирже: %s", self._config.projects_url)
        html_page = await self._http.fetch_projects_html()
        wants = self._parser.parse_wants(html_page)
        if self._config.read_after_fetch_max_sec > 0:
            read_pause = random.uniform(0.0, self._config.read_after_fetch_max_sec)
            logger.debug("Пауза после «просмотра» страницы: %.2f с", read_pause)
            await asyncio.sleep(read_pause)
        logger.info("Получено заказов в ленте: %s", len(wants))

        async with session_scope(self._session_factory) as session:
            repo = SeenWantRepository(session)
            seen_before = await repo.count_all()
            is_bootstrap = seen_before == 0

            new_wants = []
            for w in wants:
                if await repo.exists(w.id):
                    continue
                await repo.add(w.id)
                new_wants.append(w)

        if is_bootstrap and new_wants:
            logger.info(
                "Первый запуск: сохранено %s заказов без уведомлений (базовая линия)",
                len(new_wants),
            )
            return

        for w in new_wants:
            try:
                await self._notifier.send_new_want(w)
                logger.info("Уведомление отправлено: want_id=%s", w.id)
            except Exception:
                logger.exception("Не удалось уведомить о want_id=%s", w.id)
