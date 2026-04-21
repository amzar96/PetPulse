from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Numeric, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.shared.models.base import Base, CoreModel

if TYPE_CHECKING:
    from src.domains.users.models import User
    from src.domains.bookings.models import Booking


class Review(CoreModel, Base):
    __tablename__ = "reviews"
    __table_args__ = (UniqueConstraint("booking_id", name="uq_reviews_booking_id"),)

    booking_id: Mapped[str] = mapped_column(ForeignKey("bookings.id"))
    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    sitter_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    rating: Mapped[int]
    comment: Mapped[str | None]
    tip_amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=0)

    booking: Mapped[Booking] = relationship(foreign_keys=[booking_id])
    owner: Mapped[User] = relationship(foreign_keys=[owner_id])
    sitter: Mapped[User] = relationship(foreign_keys=[sitter_id])
