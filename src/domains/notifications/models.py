from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.shared.models.base import Base, CoreModel

if TYPE_CHECKING:
    from src.domains.users.models import User


class Notification(CoreModel, Base):
    __tablename__ = "notifications"

    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    title: Mapped[str] = mapped_column()
    message: Mapped[str] = mapped_column(Text)
    link: Mapped[str | None] = mapped_column(default=None)
    is_read: Mapped[bool] = mapped_column(default=False)
    read_at: Mapped[datetime | None] = mapped_column(default=None)

    user: Mapped[User] = relationship()
