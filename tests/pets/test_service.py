import pytest
from sqlalchemy.orm import Session

from src.domains.pets.schemas import PetCreate, PetUpdate
from src.domains.pets.service import PetService
from src.domains.users.models import User


class TestPetService:
    def test_create_pet(self, db: Session, test_user: User) -> None:
        service = PetService(db)
        payload = PetCreate(name="Buddy", species="Dog", breed="Golden Retriever", age=3)
        pet = service.create_pet(payload, test_user)

        assert pet.name == "Buddy"
        assert pet.species == "Dog"
        assert pet.breed == "Golden Retriever"
        assert pet.owner_id == test_user.id

        service.delete_pet(pet.id, test_user)

    def test_create_duplicate_pet_raises(self, db: Session, test_user: User) -> None:
        service = PetService(db)
        payload = PetCreate(name="Luna", species="Cat")
        pet = service.create_pet(payload, test_user)

        with pytest.raises(ValueError, match="already registered"):
            service.create_pet(payload, test_user)

        service.delete_pet(pet.id, test_user)

    def test_get_pets_by_owner(self, db: Session, test_user: User) -> None:
        service = PetService(db)
        pet1 = service.create_pet(PetCreate(name="Alpha", species="Dog"), test_user)
        pet2 = service.create_pet(PetCreate(name="Beta", species="Cat"), test_user)

        pets = service.get_pets_by_owner(test_user)
        assert len(pets) >= 2

        service.delete_pet(pet1.id, test_user)
        service.delete_pet(pet2.id, test_user)

    def test_get_pet_by_id(self, db: Session, test_user: User) -> None:
        service = PetService(db)
        pet = service.create_pet(PetCreate(name="Max", species="Dog"), test_user)

        found = service.get_pet_by_id(pet.id, test_user)
        assert found is not None
        assert found.name == "Max"

        service.delete_pet(pet.id, test_user)

    def test_update_pet(self, db: Session, test_user: User) -> None:
        service = PetService(db)
        pet = service.create_pet(PetCreate(name="Rocky", species="Dog"), test_user)

        updated = service.update_pet(pet.id, PetUpdate(breed="Labrador"), test_user)
        assert updated is not None
        assert updated.breed == "Labrador"

        service.delete_pet(pet.id, test_user)

    def test_delete_pet_soft_deletes(self, db: Session, test_user: User) -> None:
        service = PetService(db)
        pet = service.create_pet(PetCreate(name="Ghost", species="Cat"), test_user)

        result = service.delete_pet(pet.id, test_user)
        assert result is True

        found = service.get_pet_by_id(pet.id, test_user)
        assert found is None

    def test_cannot_access_other_users_pet(self, db: Session, test_user: User) -> None:
        from src.shared.models.enums import UserRole

        other_user = User(email="other@example.com", full_name="Other", role=UserRole.OWNER)
        db.add(other_user)
        db.commit()
        db.refresh(other_user)

        service = PetService(db)
        pet = service.create_pet(PetCreate(name="Private", species="Dog"), test_user)

        found = service.get_pet_by_id(pet.id, other_user)
        assert found is None

        deleted = service.delete_pet(pet.id, other_user)
        assert deleted is False

        service.delete_pet(pet.id, test_user)
        db.delete(other_user)
        db.commit()
