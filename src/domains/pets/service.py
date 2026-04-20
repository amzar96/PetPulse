import logging

from sqlalchemy.orm import Session

from src.domains.pets.models import Pet
from src.domains.pets.schemas import PetCreate, PetUpdate
from src.domains.users.models import User

logger = logging.getLogger(__name__)


class PetService:
    def __init__(self, db: Session):
        self.db = db

    def get_pets_by_owner(self, user: User) -> list[Pet]:
        return (
            self.db.query(Pet)
            .filter(Pet.owner_id == user.id, Pet.is_deleted == False)  # noqa: E712
            .order_by(Pet.name)
            .all()
        )

    def get_pet_by_id(self, pet_id: str, user: User) -> Pet | None:
        return (
            self.db.query(Pet)
            .filter(Pet.id == pet_id, Pet.owner_id == user.id, Pet.is_deleted == False)  # noqa: E712
            .first()
        )

    def create_pet(self, payload: PetCreate, user: User) -> Pet:
        existing = (
            self.db.query(Pet)
            .filter(Pet.name == payload.name, Pet.owner_id == user.id, Pet.is_deleted == False)  # noqa: E712
            .first()
        )
        if existing:
            raise ValueError(f"Pet named '{payload.name}' already registered")

        pet = Pet(**payload.model_dump(), owner_id=user.id)
        self.db.add(pet)
        self.db.commit()
        self.db.refresh(pet)
        logger.info("pet created", extra={"pet_id": pet.id, "user_id": user.id})
        return pet

    def update_pet(self, pet_id: str, payload: PetUpdate, user: User) -> Pet | None:
        pet = self.get_pet_by_id(pet_id, user)
        if not pet:
            return None

        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(pet, field, value)

        self.db.commit()
        self.db.refresh(pet)
        return pet

    def delete_pet(self, pet_id: str, user: User) -> bool:
        pet = self.get_pet_by_id(pet_id, user)
        if not pet:
            return False

        pet.is_deleted = True
        self.db.commit()
        return True
