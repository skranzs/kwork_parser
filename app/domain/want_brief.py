"""DTO заказа с биржи (минимум полей для уведомления)."""

from pydantic import BaseModel, Field


class WantBrief(BaseModel):
    """Сущность «заказ» из window.stateData.wants[]."""

    model_config = {"frozen": True}

    id: int = Field(..., ge=1)
    name: str = ""
    description: str = ""
    possible_price_limit: int | None = None
    price_limit: int | None = None
    get_price_threshold: int | None = None

    def budget_upper_rub(self) -> int | None:
        """Верхняя оценка бюджета в ₽ для фильтра (possible / priceLimit / порог)."""
        parts: list[int] = []
        if self.possible_price_limit is not None:
            parts.append(self.possible_price_limit)
        if self.price_limit is not None:
            parts.append(int(self.price_limit))
        if parts:
            return max(parts)
        if self.get_price_threshold is not None:
            return self.get_price_threshold
        return None

    def meets_min_budget(self, min_rub: int) -> bool:
        upper = self.budget_upper_rub()
        return upper is not None and upper >= min_rub

    def is_big_order(self, threshold_rub: int) -> bool:
        upper = self.budget_upper_rub()
        return upper is not None and upper >= threshold_rub
