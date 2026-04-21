from __future__ import annotations

import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Date, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.shared.models.base import Base, CoreModel

if TYPE_CHECKING:
    from src.domains.bookings.models import Booking
    from src.domains.users.models import User


class Pet(CoreModel, Base):
    __tablename__ = "pets"

    name: Mapped[str] = mapped_column()
    species: Mapped[str] = mapped_column()
    breed: Mapped[str | None] = mapped_column(default=None)
    age: Mapped[int | None] = mapped_column(default=None)
    date_of_birth: Mapped[datetime.date | None] = mapped_column(Date, default=None)
    diet: Mapped[str | None] = mapped_column(Text, default=None)
    medical: Mapped[str | None] = mapped_column(Text, default=None)
    special_instructions: Mapped[str | None] = mapped_column(Text, default=None)
    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"))

    owner: Mapped[User] = relationship(back_populates="pets")
    bookings: Mapped[list[Booking]] = relationship(back_populates="pet")
