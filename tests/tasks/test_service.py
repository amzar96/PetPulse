from decimal import Decimal

import pytest
from sqlalchemy.orm import Session

from src.domains.bookings.models import Booking
from src.domains.bookings.schemas import BookingCreate, BookingStatusUpdate
from src.domains.bookings.service import BookingService
from src.domains.pets.models import Pet
from src.domains.pets.schemas import PetCreate
from src.domains.pets.service import PetService
from src.domains.services.schemas import ServiceCreate
from src.domains.services.service import SitterServiceService
from src.domains.tasks.schemas import TaskComplete, TaskCreate
from src.domains.tasks.service import TaskService
from src.domains.users.models import User
from src.shared.models.enums import BookingStatus, TaskStatus


class TestTaskService:
    def _setup(self, db: Session, test_user: User, test_sitter: User) -> tuple[Pet, Booking]:
        pet = PetService(db).create_pet(PetCreate(name="TaskPet", species="Dog"), test_user)
        SitterServiceService(db).create_service(ServiceCreate(task_name="Walking", base_price=Decimal(15)), test_sitter)

        booking = BookingService(db).create_booking(
            BookingCreate(sitter_id=test_sitter.id, pet_id=pet.id, task_descriptions=["Walking"]),
            test_user,
        )
        return pet, booking

    def _cleanup(self, db: Session, pet: Pet, booking: Booking, test_user: User, test_sitter: User) -> None:
        BookingService(db).delete_booking(booking.id, test_user)
        PetService(db).delete_pet(pet.id, test_user)
        for s in SitterServiceService(db).get_services_by_sitter(test_sitter):
            SitterServiceService(db).delete_service(s.id, test_sitter)

    def test_create_task(self, db: Session, test_user: User, test_sitter: User) -> None:
        pet, booking = self._setup(db, test_user, test_sitter)

        service = TaskService(db)
        task = service.create_task(booking.id, TaskCreate(description="Feed the dog"), test_user)

        assert task.description == "Feed the dog"
        assert task.status == TaskStatus.TODO
        assert task.booking_id == booking.id

        self._cleanup(db, pet, booking, test_user, test_sitter)

    def test_complete_task(self, db: Session, test_user: User, test_sitter: User) -> None:
        pet, booking = self._setup(db, test_user, test_sitter)

        service = TaskService(db)
        task = service.create_task(booking.id, TaskCreate(description="Give medicine"), test_user)

        completed = service.complete_task(
            task.id,
            TaskComplete(proof_image_url="https://example.com/proof.jpg", sitter_notes="Done!"),
            test_user,
        )

        assert completed is not None
        assert completed.status == TaskStatus.DONE
        assert completed.proof_image_url == "https://example.com/proof.jpg"
        assert completed.completed_at is not None

        self._cleanup(db, pet, booking, test_user, test_sitter)

    def test_complete_already_done_task_raises(self, db: Session, test_user: User, test_sitter: User) -> None:
        pet, booking = self._setup(db, test_user, test_sitter)

        service = TaskService(db)
        task = service.create_task(booking.id, TaskCreate(description="Playtime"), test_user)
        service.complete_task(task.id, TaskComplete(), test_user)

        with pytest.raises(ValueError, match="already completed"):
            service.complete_task(task.id, TaskComplete(), test_user)

        self._cleanup(db, pet, booking, test_user, test_sitter)

    def test_all_tasks_done_completes_booking(self, db: Session, test_user: User, test_sitter: User) -> None:
        pet, booking = self._setup(db, test_user, test_sitter)

        # Activate the booking first
        BookingService(db).update_status(booking.id, BookingStatusUpdate(status=BookingStatus.ACTIVE), test_user)

        service = TaskService(db)
        # Get auto-created task from booking and complete it
        tasks = service.get_tasks_by_booking(booking.id, test_user)
        for task in tasks:
            service.complete_task(task.id, TaskComplete(), test_user)

        # Refresh booking to check status
        db.refresh(booking)
        assert booking.status == BookingStatus.COMPLETED

        self._cleanup(db, pet, booking, test_user, test_sitter)
