from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.shared.models.base import Base, CoreModel

if TYPE_CHECKING:
    from src.domains.users.models import User


class SitterService(CoreModel, Base):
    __tablename__ = "sitter_services"

    sitter_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    task_name: Mapped[str] = mapped_column()
    base_price: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    is_custom: Mapped[bool] = mapped_column(default=False)

    sitter: Mapped[User] = relationship(back_populates="sitter_services")
