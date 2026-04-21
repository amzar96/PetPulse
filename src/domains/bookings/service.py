import logging
from decimal import Decimal

from sqlalchemy.orm import Session
from sqlalchemy.orm import joinedload

from src.domains.bookings.models import Booking
from src.domains.bookings.schemas import BookingCreate, BookingStatusUpdate
from src.domains.notifications.schemas import NotificationCreate
from src.domains.notifications.service import NotificationService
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

    def _task_price_map(self, sitter_id: str) -> dict[str, Decimal]:
        sitter_services = (
            self.db.query(SitterService)
            .filter(
                SitterService.sitter_id == sitter_id,
                SitterService.is_deleted == False,  # noqa: E712
            )
            .all()
        )
        return {s.task_name: s.base_price for s in sitter_services}

    def _hydrate_booking_total(self, booking: Booking) -> Booking:
        if booking.total_price and booking.total_price > 0:
            return booking

        service_price_map = self._task_price_map(booking.sitter_id)
        tasks = booking.tasks or []
        if not tasks:
            return booking

        total_price = Decimal("0")
        for task in tasks:
            total_price += service_price_map.get(task.description, Decimal("0"))

        booking.total_price = total_price
        return booking

    def recalculate_booking_total(self, booking: Booking) -> Decimal:
        service_price_map = self._task_price_map(booking.sitter_id)
        total_price = Decimal("0")
        for task in booking.tasks or []:
            total_price += service_price_map.get(task.description, Decimal("0"))

        booking.total_price = total_price
        self.db.commit()
        self.db.refresh(booking)
        return total_price

    def backfill_booking_totals(self) -> int:
        bookings = (
            self.db.query(Booking)
            .options(joinedload(Booking.tasks))
            .filter(Booking.is_deleted == False)  # noqa: E712
            .all()
        )

        updated = 0
        for booking in bookings:
            if booking.tasks and (booking.total_price is None or booking.total_price == 0):
                self.recalculate_booking_total(booking)
                updated += 1

        return updated

    def get_bookings_by_owner(self, user: User) -> list[Booking]:
        bookings = (
            self.db.query(Booking)
            .options(joinedload(Booking.owner), joinedload(Booking.sitter), joinedload(Booking.pet), joinedload(Booking.tasks))
            .filter(Booking.owner_id == user.id, Booking.is_deleted == False)  # noqa: E712
            .order_by(Booking.created_at.desc())
            .all()
        )
        return [self._hydrate_booking_total(b) for b in bookings]

    def get_bookings_by_sitter(self, user: User) -> list[Booking]:
        bookings = (
            self.db.query(Booking)
            .options(joinedload(Booking.owner), joinedload(Booking.sitter), joinedload(Booking.pet), joinedload(Booking.tasks))
            .filter(Booking.sitter_id == user.id, Booking.is_deleted == False)  # noqa: E712
            .order_by(Booking.created_at.desc())
            .all()
        )
        return [self._hydrate_booking_total(b) for b in bookings]

    def get_booking_by_id(self, booking_id: str, user: User) -> Booking | None:
        booking = (
            self.db.query(Booking)
            .options(joinedload(Booking.owner), joinedload(Booking.sitter), joinedload(Booking.pet), joinedload(Booking.tasks))
            .filter(
                Booking.id == booking_id,
                Booking.is_deleted == False,  # noqa: E712
                (Booking.owner_id == user.id) | (Booking.sitter_id == user.id),
            )
            .first()
        )
        return self._hydrate_booking_total(booking) if booking else None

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
        booking = self._hydrate_booking_total(booking)
        NotificationService(self.db).create_notification(
            NotificationCreate(
                user_id=payload.sitter_id,
                title="New booking request",
                message=f"{user.full_name} requested care for a pet.",
                link=f"/app/sitter-home",
            )
        )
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
        booking = self._hydrate_booking_total(booking)
        if payload.status == BookingStatus.ACTIVE:
            NotificationService(self.db).create_notification(
                NotificationCreate(
                    user_id=booking.owner_id,
                    title="Booking accepted",
                    message=f"{booking.sitter.full_name if booking.sitter else 'Your sitter'} accepted your booking.",
                    link=f"/app/booking/{booking.id}",
                )
            )
        elif payload.status == BookingStatus.CANCELLED:
            NotificationService(self.db).create_notification(
                NotificationCreate(
                    user_id=booking.owner_id,
                    title="Booking declined",
                    message=f"{booking.sitter.full_name if booking.sitter else 'Your sitter'} declined your booking.",
                    link=f"/app/booking/{booking.id}",
                )
            )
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
