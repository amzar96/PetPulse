from datetime import datetime

from pydantic import BaseModel


class PetCreate(BaseModel):
    name: str
    species: str
    breed: str | None = None
    age: int | None = None
    special_instructions: str | None = None


class PetUpdate(BaseModel):
    name: str | None = None
    species: str | None = None
    breed: str | None = None
    age: int | None = None
    special_instructions: str | None = None


class PetResponse(BaseModel):
    id: str
    name: str
    species: str
    breed: str | None
    age: int | None
    special_instructions: str | None
    owner_id: str
    created_at: datetime

    model_config = {"from_attributes": True}
