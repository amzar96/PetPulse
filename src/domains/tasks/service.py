import logging
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from src.domains.bookings.models import Booking
from src.domains.tasks.models import Task
from src.domains.tasks.schemas import TaskComplete, TaskCreate, TaskUpdate
from src.domains.users.models import User
from src.shared.models.enums import BookingStatus, TaskStatus

logger = logging.getLogger(__name__)


class TaskService:
    def __init__(self, db: Session):
        self.db = db

    def _get_booking_for_user(self, booking_id: str, user: User) -> Booking | None:
        return (
            self.db.query(Booking)
            .filter(
                Booking.id == booking_id,
                Booking.is_deleted == False,  # noqa: E712
                (Booking.owner_id == user.id) | (Booking.sitter_id == user.id),
            )
            .first()
        )

    def get_tasks_by_booking(self, booking_id: str, user: User) -> list[Task]:
        booking = self._get_booking_for_user(booking_id, user)
        if not booking:
            return []

        return (
            self.db.query(Task)
            .filter(Task.booking_id == booking_id, Task.is_deleted == False)  # noqa: E712
            .order_by(Task.created_at)
            .all()
        )

    def get_task_by_id(self, task_id: str, user: User) -> Task | None:
        task = (
            self.db.query(Task)
            .filter(Task.id == task_id, Task.is_deleted == False)  # noqa: E712
            .first()
        )
        if not task:
            return None

        booking = self._get_booking_for_user(task.booking_id, user)
        if not booking:
            return None

        return task

    def create_task(self, booking_id: str, payload: TaskCreate, user: User) -> Task:
        booking = self._get_booking_for_user(booking_id, user)
        if not booking:
            raise ValueError("Booking not found")

        task = Task(
            booking_id=booking_id,
            description=payload.description,
            status=TaskStatus.TODO,
        )
        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)
        logger.info("task created", extra={"task_id": task.id, "booking_id": booking_id})
        return task

    def update_task(self, task_id: str, payload: TaskUpdate, user: User) -> Task | None:
        task = self.get_task_by_id(task_id, user)
        if not task:
            return None

        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(task, field, value)

        self.db.commit()
        self.db.refresh(task)
        return task

    def complete_task(self, task_id: str, payload: TaskComplete, user: User) -> Task | None:
        task = self.get_task_by_id(task_id, user)
        if not task:
            return None

        if task.status == TaskStatus.DONE:
            raise ValueError("Task is already completed")

        task.status = TaskStatus.DONE
        task.completed_at = datetime.now(timezone.utc)
        task.proof_image_url = payload.proof_image_url
        task.sitter_notes = payload.sitter_notes

        self.db.commit()
        self.db.refresh(task)

        self._check_all_tasks_done(task.booking_id)

        logger.info("task completed", extra={"task_id": task.id, "booking_id": task.booking_id})
        return task

    def _check_all_tasks_done(self, booking_id: str) -> None:
        pending_tasks = (
            self.db.query(Task)
            .filter(
                Task.booking_id == booking_id,
                Task.status != TaskStatus.DONE,
                Task.is_deleted == False,  # noqa: E712
            )
            .count()
        )

        if pending_tasks == 0:
            booking = self.db.query(Booking).filter(Booking.id == booking_id).first()
            if booking and booking.status == BookingStatus.ACTIVE:
                booking.status = BookingStatus.COMPLETED
                self.db.commit()
                logger.info("all tasks done, booking completed", extra={"booking_id": booking_id})

    def delete_task(self, task_id: str, user: User) -> bool:
        task = self.get_task_by_id(task_id, user)
        if not task:
            return False

        task.is_deleted = True
        self.db.commit()
        return True
