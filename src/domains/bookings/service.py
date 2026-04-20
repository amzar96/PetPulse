import logging
from decimal import Decimal

from sqlalchemy.orm import Session

from src.domains.bookings.models import Booking
from src.domains.bookings.schemas import BookingCreate, BookingStatusUpdate
from src.domains.services.models import SitterService
from src.domains.tasks.models import Task
from src.domains.users.models import User
from src.shared.models.enums import BookingStatus, TaskStatus

logger = logging.getLogger(__name__)

VALID_TRANSITIONS: dict[BookingStatus, set[BookingStatus]] = {
    BookingStatus.PENDING: {BookingStatus.ACTIVE, BookingStatus.CANCELLED},
    BookingStatus.ACTIVE: {BookingStatus.COMPLETED, BookingStatus.CANCELLED},
    BookingStatus.COMPLETED: set(),
    BookingStatus.CANCELLED: set(),
}


class BookingService:
    def __init__(self, db: Session):
        self.db = db

    def get_bookings_by_owner(self, user: User) -> list[Booking]:
        return (
            self.db.query(Booking)
            .filter(Booking.owner_id == user.id, Booking.is_deleted == False)  # noqa: E712
            .order_by(Booking.created_at.desc())
            .all()
        )

    def get_bookings_by_sitter(self, user: User) -> list[Booking]:
        return (
            self.db.query(Booking)
            .filter(Booking.sitter_id == user.id, Booking.is_deleted == False)  # noqa: E712
            .order_by(Booking.created_at.desc())
            .all()
        )

    def get_booking_by_id(self, booking_id: str, user: User) -> Booking | None:
        return (
            self.db.query(Booking)
            .filter(
                Booking.id == booking_id,
                Booking.is_deleted == False,  # noqa: E712
                (Booking.owner_id == user.id) | (Booking.sitter_id == user.id),
            )
            .first()
        )

    def create_booking(self, payload: BookingCreate, user: User) -> Booking:
        sitter_services = (
            self.db.query(SitterService)
            .filter(
                SitterService.sitter_id == payload.sitter_id,
                SitterService.is_deleted == False,  # noqa: E712
            )
            .all()
        )

        service_price_map = {s.task_name: s.base_price for s in sitter_services}
        total_price = Decimal("0")
        for desc in payload.task_descriptions:
            total_price += service_price_map.get(desc, Decimal("0"))

        booking = Booking(
            owner_id=user.id,
            sitter_id=payload.sitter_id,
            pet_id=payload.pet_id,
            status=BookingStatus.PENDING,
            total_price=total_price,
        )
        self.db.add(booking)
        self.db.flush()

        for desc in payload.task_descriptions:
            task = Task(
                booking_id=booking.id,
                description=desc,
                status=TaskStatus.TODO,
            )
            self.db.add(task)

        self.db.commit()
        self.db.refresh(booking)
        logger.info("booking created", extra={"booking_id": booking.id, "owner_id": user.id})
        return booking

    def update_status(self, booking_id: str, payload: BookingStatusUpdate, user: User) -> Booking | None:
        booking = self.get_booking_by_id(booking_id, user)
        if not booking:
            return None

        if payload.status not in VALID_TRANSITIONS.get(booking.status, set()):
            raise ValueError(f"Cannot transition from {booking.status.value} to {payload.status.value}")

        booking.status = payload.status
        self.db.commit()
        self.db.refresh(booking)
        logger.info(
            "booking status updated",
            extra={"booking_id": booking.id, "status": payload.status.value},
        )
        return booking

    def delete_booking(self, booking_id: str, user: User) -> bool:
        booking = self.get_booking_by_id(booking_id, user)
        if not booking:
            return False

        booking.is_deleted = True
        self.db.commit()
        return True
