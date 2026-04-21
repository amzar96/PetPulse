from datetime import datetime, timezone

from sqlalchemy.orm import Session

from src.domains.notifications.models import Notification
from src.domains.notifications.schemas import NotificationCreate
from src.domains.users.models import User


class NotificationService:
    def __init__(self, db: Session):
        self.db = db

    def create_notification(self, payload: NotificationCreate) -> Notification:
        notif = Notification(
            user_id=payload.user_id,
            title=payload.title,
            message=payload.message,
            link=payload.link,
        )
        self.db.add(notif)
        self.db.commit()
        self.db.refresh(notif)
        return notif

    def list_notifications(self, user: User) -> list[Notification]:
        return (
            self.db.query(Notification)
            .filter(Notification.user_id == user.id, Notification.is_deleted == False)  # noqa: E712
            .order_by(Notification.created_at.desc())
            .all()
        )

    def unread_count(self, user: User) -> int:
        return (
            self.db.query(Notification)
            .filter(
                Notification.user_id == user.id,
                Notification.is_deleted == False,  # noqa: E712
                Notification.is_read == False,  # noqa: E712
            )
            .count()
        )

    def mark_read(self, notification_id: str, user: User) -> Notification | None:
        notif = (
            self.db.query(Notification)
            .filter(Notification.id == notification_id, Notification.user_id == user.id, Notification.is_deleted == False)  # noqa: E712
            .first()
        )
        if not notif:
            return None
        notif.is_read = True
        notif.read_at = datetime.now(timezone.utc)
        self.db.commit()
        self.db.refresh(notif)
        return notif
