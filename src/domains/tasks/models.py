from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Enum, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.shared.models.base import Base, CoreModel
from src.shared.models.enums import TaskStatus

if TYPE_CHECKING:
    from src.domains.bookings.models import Booking


class Task(CoreModel, Base):
    __tablename__ = "tasks"

    booking_id: Mapped[str] = mapped_column(ForeignKey("bookings.id"))
    description: Mapped[str] = mapped_column()
    status: Mapped[TaskStatus] = mapped_column(Enum(TaskStatus), default=TaskStatus.TODO)
    completed_at: Mapped[datetime | None] = mapped_column(default=None)
    proof_image_url: Mapped[str | None] = mapped_column(default=None)
    sitter_notes: Mapped[str | None] = mapped_column(Text, default=None)

    booking: Mapped[Booking] = relationship(back_populates="tasks")
