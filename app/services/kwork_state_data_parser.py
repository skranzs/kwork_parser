"""Извлечение JSON window.stateData и списка wants из HTML."""

import json
import logging
from json import JSONDecodeError, JSONDecoder

from app.core import constants
from app.domain.want_brief import WantBrief

logger = logging.getLogger(__name__)


class KworkStateDataParser:
    """Парсер встроенного state на странице /projects."""

    def __init__(self, expected_fc: int) -> None:
        self._expected_fc = expected_fc

    def parse_wants(self, html: str) -> list[WantBrief]:
        """Возвращает заказы из stateData; при ошибке — исключение наверх."""
        idx = html.find(constants.STATE_DATA_MARKER)
        if idx < 0:
            msg = "В HTML не найден window.stateData"
            logger.error(msg)
            raise ValueError(msg)

        start = idx + len(constants.STATE_DATA_MARKER)
        decoder = JSONDecoder()
        try:
            state, _end = decoder.raw_decode(html[start:])
        except JSONDecodeError as e:
            logger.exception("Не удалось разобрать JSON stateData")
            raise ValueError("Невалидный JSON в stateData") from e

        url_params = state.get("urlParametersView") or {}
        fc = url_params.get("fc")
        if fc is not None and int(fc) != self._expected_fc:
            logger.warning(
                "В stateData fc=%s, ожидали fc=%s (возможен редирект/куки)",
                fc,
                self._expected_fc,
            )

        raw_wants = state.get("wants")
        if not isinstance(raw_wants, list):
            logger.warning("stateData.wants отсутствует или не список")
            return []

        result: list[WantBrief] = []
        for item in raw_wants:
            if not isinstance(item, dict):
                continue
            try:
                wid = item.get("id")
                if wid is None:
                    continue
                result.append(
                    WantBrief(
                        id=int(wid),
                        name=str(item.get("name") or ""),
                        description=str(item.get("description") or ""),
                        possible_price_limit=_int_or_none(item.get("possiblePriceLimit")),
                        price_limit=_int_or_none(item.get("priceLimit")),
                    )
                )
            except (TypeError, ValueError) as e:
                logger.debug("Пропуск элемента wants: %s", e)
                continue

        return result


def _int_or_none(value: object) -> int | None:
    if value is None or value == "":
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None
