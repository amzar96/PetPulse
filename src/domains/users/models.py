from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Enum, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.shared.models.base import Base, CoreModel
from src.shared.models.enums import UserRole

if TYPE_CHECKING:
    from src.domains.bookings.models import Booking
    from src.domains.pets.models import Pet
    from src.domains.services.models import SitterService


class User(CoreModel, Base):
    __tablename__ = "users"
    __table_args__ = (UniqueConstraint("email", "role", name="uq_users_email_role"),)

    full_name: Mapped[str] = mapped_column(index=True)
    email: Mapped[str] = mapped_column(index=True)
    phone: Mapped[str | None] = mapped_column(default=None)
    bio: Mapped[str | None] = mapped_column(default=None)
    location: Mapped[str | None] = mapped_column(default=None)
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), default=UserRole.OWNER)
    picture_url: Mapped[str | None] = mapped_column(default=None)

    pets: Mapped[list[Pet]] = relationship(back_populates="owner")
    sitter_services: Mapped[list[SitterService]] = relationship(back_populates="sitter")
    owner_bookings: Mapped[list[Booking]] = relationship(back_populates="owner", foreign_keys="Booking.owner_id")
    sitter_bookings: Mapped[list[Booking]] = relationship(back_populates="sitter", foreign_keys="Booking.sitter_id")
