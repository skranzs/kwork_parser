"""Отправка уведомлений в Telegram через aiogram 3.x."""

import html as html_lib
import logging

from aiogram import Bot
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramAPIError
from aiogram.types import LinkPreviewOptions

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
        no_preview = LinkPreviewOptions(is_disabled=True)
        try:
            await self._bot.send_message(
                chat_id=self._chat_id,
                text=text,
                link_preview_options=no_preview,
            )
            if want.is_big_order(self._config.big_order_budget_rub):
                n = self._config.big_order_extra_messages_count
                for i in range(n):
                    await self._bot.send_message(
                        chat_id=self._chat_id,
                        text=constants.MSG_BIG_ORDER_ALERT,
                        link_preview_options=no_preview,
                    )
                    logger.debug(
                        "Доп. сообщение «жирный заказ» %s/%s want_id=%s",
                        i + 1,
                        n,
                        want.id,
                    )
        except TelegramAPIError:
            logger.exception(
                "Telegram API error при отправке want_id=%s",
                want.id,
            )
            raise

    def _format_message(self, want: WantBrief) -> str:
        header = constants.MSG_NEW_WANT_HEADER
        project_url = self._config.want_view_url(want.id)
        budget = self._budget_line(want)
        desc_block = self._format_description(want.description)

        lines = [
            f"<b>{html_lib.escape(header)}</b>",
            "",
            f"<b>{constants.MSG_FIELD_TITLE}:</b> {html_lib.escape(want.name)}",
            f"<b>{constants.MSG_FIELD_BUDGET}:</b> {html_lib.escape(budget)}",
            f"<b>{constants.MSG_FIELD_LINK}:</b> "
            f'<a href="{html_lib.escape(project_url)}">'
            f"{html_lib.escape(constants.MSG_LINK_ANCHOR_TEXT)}</a>",
            "",
            f"<b>{constants.MSG_FIELD_DESCRIPTION}:</b>",
            desc_block,
        ]
        return "\n".join(lines)

    @staticmethod
    def _format_description(raw: str) -> str:
        """Текст с Kwork часто содержит HTML-сущности (&rarr; и т.д.) — показываем как обычный текст."""
        text = raw.strip()
        if not text:
            return "—"
        text = html_lib.unescape(text)
        if len(text) > constants.MSG_TRUNCATE_DESC:
            text = text[: constants.MSG_TRUNCATE_DESC] + "…"
        return html_lib.escape(text)

    @staticmethod
    def _budget_line(want: WantBrief) -> str:
        if want.possible_price_limit is not None:
            return f"до {want.possible_price_limit} ₽"
        if want.price_limit is not None:
            return f"{want.price_limit} ₽"
        return "не указан"
