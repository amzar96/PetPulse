import datetime

from pydantic import BaseModel


class PetCreate(BaseModel):
    name: str
    species: str
    breed: str | None = None
    age: int | None = None
    date_of_birth: datetime.date | None = None
    diet: str | None = None
    medical: str | None = None
    special_instructions: str | None = None


class PetUpdate(BaseModel):
    name: str | None = None
    species: str | None = None
    breed: str | None = None
    age: int | None = None
    date_of_birth: datetime.date | None = None
    diet: str | None = None
    medical: str | None = None
    special_instructions: str | None = None


class PetResponse(BaseModel):
    id: str
    name: str
    species: str
    breed: str | None
    age: int | None
    date_of_birth: datetime.date | None = None
    diet: str | None = None
    medical: str | None = None
    special_instructions: str | None
    owner_id: str
    created_at: datetime.datetime

    model_config = {"from_attributes": True}
