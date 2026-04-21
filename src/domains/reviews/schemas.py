from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field


class ReviewCreate(BaseModel):
    booking_id: str
    rating: int = Field(ge=1, le=5)
    comment: str | None = None
    tip_amount: Decimal = Field(default=Decimal("0"), ge=0)


class ReviewResponse(BaseModel):
    id: str
    booking_id: str
    owner_id: str
    sitter_id: str
    rating: int
    comment: str | None
    tip_amount: Decimal
    created_at: datetime

    model_config = {"from_attributes": True}
