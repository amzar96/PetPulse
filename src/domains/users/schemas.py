from datetime import datetime

from pydantic import BaseModel

from src.shared.models.enums import UserRole


class UserUpdate(BaseModel):
    full_name: str | None = None
    phone: str | None = None
    bio: str | None = None
    location: str | None = None
    role: UserRole | None = None


class UserResponse(BaseModel):
    id: str
    full_name: str
    email: str
    phone: str | None
    bio: str | None
    location: str | None
    role: UserRole
    picture_url: str | None
    created_at: datetime

    model_config = {"from_attributes": True}
