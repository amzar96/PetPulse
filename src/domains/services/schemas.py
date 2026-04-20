from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel


class ServiceCreate(BaseModel):
    task_name: str
    base_price: Decimal
    is_custom: bool = False


class ServiceUpdate(BaseModel):
    task_name: str | None = None
    base_price: Decimal | None = None
    is_custom: bool | None = None


class ServiceResponse(BaseModel):
    id: str
    sitter_id: str
    task_name: str
    base_price: Decimal
    is_custom: bool
    created_at: datetime

    model_config = {"from_attributes": True}
