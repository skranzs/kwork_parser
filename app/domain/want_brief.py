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
