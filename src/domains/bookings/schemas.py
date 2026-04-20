from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel

from src.shared.models.enums import BookingStatus


class BookingCreate(BaseModel):
    sitter_id: str
    pet_id: str
    task_descriptions: list[str]


class BookingStatusUpdate(BaseModel):
    status: BookingStatus


class BookingResponse(BaseModel):
    id: str
    owner_id: str
    sitter_id: str
    pet_id: str
    status: BookingStatus
    total_price: Decimal
    created_at: datetime

    model_config = {"from_attributes": True}
