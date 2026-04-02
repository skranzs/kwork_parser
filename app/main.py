"""Точка входа: опрос биржи Kwork и уведомления в Telegram."""

import asyncio
import logging
import sys
from pathlib import Path

import httpx

from app.core import constants
from app.core.config import AppConfig
from app.db.session import create_engine, create_session_factory, init_db
from app.services.kwork_http_client import KworkHttpClient
from app.services.kwork_state_data_parser import KworkStateDataParser
from app.services.kwork_watch_service import KworkWatchService
from app.services.telegram_notify_service import TelegramNotifyService


def _setup_logging(level_name: str) -> None:
    level = getattr(logging, level_name.upper(), logging.INFO)
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        stream=sys.stdout,
    )


async def _async_main() -> None:
    config = AppConfig()
    _setup_logging(config.log_level)

    db_path = Path("data")
    db_path.mkdir(parents=True, exist_ok=True)

    engine = create_engine(config.database_url)
    await init_db(engine)
    session_factory = create_session_factory(engine)

    limits = httpx.Limits(max_keepalive_connections=5, max_connections=10)
    timeout = httpx.Timeout(constants.DEFAULT_TIMEOUT_SEC)
    async with httpx.AsyncClient(
        timeout=timeout,
        limits=limits,
        max_redirects=constants.MAX_REDIRECTS,
    ) as http_client:
        kwork_http = KworkHttpClient(http_client, config)
        parser = KworkStateDataParser(config.kwork_filter_category_id)
        bot = TelegramNotifyService.create_bot(config.telegram_bot_token)
        notifier = TelegramNotifyService(
            bot,
            config.telegram_chat_id,
            config,
        )
        watcher = KworkWatchService(
            config,
            kwork_http,
            parser,
            session_factory,
            notifier,
        )
        try:
            await watcher.run_forever()
        finally:
            await bot.session.close()

    await engine.dispose()


def main() -> None:
    try:
        asyncio.run(_async_main())
    except KeyboardInterrupt:
        logging.getLogger(__name__).info("Останов по Ctrl+C")


if __name__ == "__main__":
    main()
