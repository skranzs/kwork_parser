"""Оркестратор: опрос Kwork → новые id → Telegram."""

import asyncio
import logging
import random

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.core.config import AppConfig
from app.domain.want_brief import WantBrief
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
        fc_list = self._config.filter_category_ids
        logger.info(
            "Старт мониторинга fc=%s (интервал %.1f–%.1f с)",
            fc_list,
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
        new_wants: list[WantBrief] = []
        total_in_feed = 0

        async with session_scope(self._session_factory) as session:
            repo = SeenWantRepository(session)
            seen_before = await repo.count_all()
            is_bootstrap = seen_before == 0

            for fc in self._config.filter_category_ids:
                url = self._config.projects_url_for_fc(fc)
                logger.info("Запрос к бирже: %s", url)
                html_page = await self._http.fetch_projects_html(fc)
                wants = self._parser.parse_wants(html_page, fc)
                if self._config.read_after_fetch_max_sec > 0:
                    read_pause = random.uniform(
                        0.0,
                        self._config.read_after_fetch_max_sec,
                    )
                    logger.debug(
                        "Пауза после «просмотра» fc=%s: %.2f с",
                        fc,
                        read_pause,
                    )
                    await asyncio.sleep(read_pause)
                total_in_feed += len(wants)
                logger.info("fc=%s: в ленте заказов: %s", fc, len(wants))

                for w in wants:
                    if await repo.exists(w.id):
                        continue
                    await repo.add(w.id)
                    new_wants.append(w)

        logger.info("Всего заказов по всем fc: %s", total_in_feed)

        if is_bootstrap and new_wants:
            logger.info(
                "Первый запуск: сохранено %s новых id без уведомлений (базовая линия)",
                len(new_wants),
            )
            return

        min_rub = self._config.notify_min_budget_rub
        for w in new_wants:
            if not w.meets_min_budget(min_rub):
                logger.info(
                    "Пропуск уведомления want_id=%s: бюджет < %s ₽ (оценка %s)",
                    w.id,
                    min_rub,
                    w.budget_upper_rub(),
                )
                continue
            try:
                await self._notifier.send_new_want(w)
                logger.info("Уведомление отправлено: want_id=%s", w.id)
            except Exception:
                logger.exception("Не удалось уведомить о want_id=%s", w.id)
