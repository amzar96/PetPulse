from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import Enum, ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.shared.models.base import Base, CoreModel
from src.shared.models.enums import BookingStatus

if TYPE_CHECKING:
    from src.domains.pets.models import Pet
    from src.domains.tasks.models import Task
    from src.domains.users.models import User


class Booking(CoreModel, Base):
    __tablename__ = "bookings"

    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    sitter_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    pet_id: Mapped[str] = mapped_column(ForeignKey("pets.id"))
    status: Mapped[BookingStatus] = mapped_column(Enum(BookingStatus), default=BookingStatus.PENDING)
    total_price: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=0)

    owner: Mapped[User] = relationship(back_populates="owner_bookings", foreign_keys=[owner_id])
    sitter: Mapped[User] = relationship(back_populates="sitter_bookings", foreign_keys=[sitter_id])
    pet: Mapped[Pet] = relationship(back_populates="bookings")
    tasks: Mapped[list[Task]] = relationship(back_populates="booking")
