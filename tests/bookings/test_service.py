from decimal import Decimal

import pytest
from sqlalchemy.orm import Session

from src.domains.bookings.schemas import BookingCreate, BookingStatusUpdate
from src.domains.bookings.service import BookingService
from src.domains.pets.models import Pet
from src.domains.pets.schemas import PetCreate
from src.domains.pets.service import PetService
from src.domains.services.schemas import ServiceCreate
from src.domains.services.service import SitterServiceService
from src.domains.users.models import User
from src.shared.models.enums import BookingStatus


class TestBookingService:
    def _setup_booking_data(self, db: Session, test_user: User, test_sitter: User) -> Pet:
        pet_service = PetService(db)
        pet = pet_service.create_pet(PetCreate(name="TestPet", species="Dog"), test_user)

        sitter_service = SitterServiceService(db)
        sitter_service.create_service(ServiceCreate(task_name="Walking", base_price=Decimal(15)), test_sitter)
        sitter_service.create_service(ServiceCreate(task_name="Feeding", base_price=Decimal(10)), test_sitter)

        return pet

    def _cleanup(self, db: Session, pet: Pet, test_user: User, test_sitter: User) -> None:
        PetService(db).delete_pet(pet.id, test_user)
        for s in SitterServiceService(db).get_services_by_sitter(test_sitter):
            SitterServiceService(db).delete_service(s.id, test_sitter)

    def test_create_booking_with_price_calculation(self, db: Session, test_user: User, test_sitter: User) -> None:
        pet = self._setup_booking_data(db, test_user, test_sitter)

        service = BookingService(db)
        payload = BookingCreate(
            sitter_id=test_sitter.id,
            pet_id=pet.id,
            task_descriptions=["Walking", "Feeding"],
        )
        booking = service.create_booking(payload, test_user)

        assert booking.owner_id == test_user.id
        assert booking.sitter_id == test_sitter.id
        assert booking.status == BookingStatus.PENDING
        assert booking.total_price == 25

        service.delete_booking(booking.id, test_user)
        self._cleanup(db, pet, test_user, test_sitter)

    def test_valid_status_transition(self, db: Session, test_user: User, test_sitter: User) -> None:
        pet = self._setup_booking_data(db, test_user, test_sitter)

        service = BookingService(db)
        booking = service.create_booking(
            BookingCreate(sitter_id=test_sitter.id, pet_id=pet.id, task_descriptions=["Walking"]),
            test_user,
        )

        updated = service.update_status(booking.id, BookingStatusUpdate(status=BookingStatus.ACTIVE), test_user)
        assert updated is not None
        assert updated.status == BookingStatus.ACTIVE

        service.delete_booking(booking.id, test_user)
        self._cleanup(db, pet, test_user, test_sitter)

    def test_invalid_status_transition_raises(self, db: Session, test_user: User, test_sitter: User) -> None:
        pet = self._setup_booking_data(db, test_user, test_sitter)

        service = BookingService(db)
        booking = service.create_booking(
            BookingCreate(sitter_id=test_sitter.id, pet_id=pet.id, task_descriptions=["Walking"]),
            test_user,
        )

        with pytest.raises(ValueError, match="Cannot transition"):
            service.update_status(booking.id, BookingStatusUpdate(status=BookingStatus.COMPLETED), test_user)

        service.delete_booking(booking.id, test_user)
        self._cleanup(db, pet, test_user, test_sitter)
