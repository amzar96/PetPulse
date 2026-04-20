from datetime import datetime

from pydantic import BaseModel

from src.shared.models.enums import TaskStatus


class TaskCreate(BaseModel):
    description: str


class TaskUpdate(BaseModel):
    description: str | None = None


class TaskComplete(BaseModel):
    proof_image_url: str | None = None
    sitter_notes: str | None = None


class TaskResponse(BaseModel):
    id: str
    booking_id: str
    description: str
    status: TaskStatus
    completed_at: datetime | None
    proof_image_url: str | None
    sitter_notes: str | None
    created_at: datetime

    model_config = {"from_attributes": True}
