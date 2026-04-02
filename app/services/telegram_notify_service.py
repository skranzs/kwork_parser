"""Отправка уведомлений в Telegram через aiogram 3.x."""

import html
import logging

from aiogram import Bot
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramAPIError

from app.core import constants
from app.core.config import AppConfig
from app.domain.want_brief import WantBrief

logger = logging.getLogger(__name__)


class TelegramNotifyService:
    """Форматирование и отправка сообщений о новых заказах."""

    def __init__(self, bot: Bot, chat_id: int, config: AppConfig) -> None:
        self._bot = bot
        self._chat_id = chat_id
        self._config = config

    @staticmethod
    def create_bot(token: str) -> Bot:
        return Bot(
            token=token,
            default=DefaultBotProperties(parse_mode=ParseMode.HTML),
        )

    async def send_new_want(self, want: WantBrief) -> None:
        text = self._format_message(want)
        try:
            await self._bot.send_message(chat_id=self._chat_id, text=text)
        except TelegramAPIError:
            logger.exception(
                "Telegram API error при отправке want_id=%s",
                want.id,
            )
            raise

    def _format_message(self, want: WantBrief) -> str:
        fc = self._config.kwork_filter_category_id
        header = constants.MSG_NEW_WANT_HEADER.format(fc=fc)
        list_url = self._config.projects_url
        budget = self._budget_line(want)
        desc = want.description.strip()
        if len(desc) > constants.MSG_TRUNCATE_DESC:
            desc = desc[: constants.MSG_TRUNCATE_DESC] + "…"

        lines = [
            f"<b>{html.escape(header)}</b>",
            "",
            f"<b>{constants.MSG_FIELD_TITLE}:</b> {html.escape(want.name)}",
            f"<b>{constants.MSG_FIELD_ID}:</b> <code>{want.id}</code>",
            f"<b>{constants.MSG_FIELD_BUDGET}:</b> {html.escape(budget)}",
            f"<b>{constants.MSG_LIST_URL}:</b> {html.escape(list_url)}",
            "",
            f"<b>{constants.MSG_FIELD_DESCRIPTION}:</b>",
            html.escape(desc) if desc else "—",
        ]
        return "\n".join(lines)

    @staticmethod
    def _budget_line(want: WantBrief) -> str:
        if want.possible_price_limit is not None:
            return f"до {want.possible_price_limit} ₽"
        if want.price_limit is not None:
            return f"{want.price_limit} ₽"
        return "не указан"
