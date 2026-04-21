from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field

from src.shared.models.enums import BookingStatus
from src.domains.pets.schemas import PetResponse
from src.domains.tasks.schemas import TaskResponse
from src.domains.users.schemas import UserResponse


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
    owner: UserResponse | None = None
    sitter: UserResponse | None = None
    pet: PetResponse | None = None
    tasks: list[TaskResponse] = Field(default_factory=list)

    model_config = {"from_attributes": True}
