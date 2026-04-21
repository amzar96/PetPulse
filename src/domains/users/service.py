import logging

from sqlalchemy.orm import Session

from src.domains.users.models import User
from src.domains.users.schemas import UserUpdate
from src.shared.models.enums import UserRole

logger = logging.getLogger(__name__)


class UserService:
    def __init__(self, db: Session):
        self.db = db

    def get_user_by_id(self, user_id: str) -> User | None:
        return (
            self.db.query(User)
            .filter(User.id == user_id, User.is_deleted == False)  # noqa: E712
            .first()
        )

    def get_user_by_email(self, email: str) -> User | None:
        return (
            self.db.query(User)
            .filter(User.email == email, User.is_deleted == False)  # noqa: E712
            .first()
        )

    def update_user(self, user: User, payload: UserUpdate) -> User:
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(user, field, value)

        self.db.commit()
        self.db.refresh(user)
        logger.info("user updated", extra={"user_id": user.id})
        return user

    def list_by_role(self, role: UserRole, page: int = 1, page_size: int = 20) -> tuple[list[User], int]:
        query = (
            self.db.query(User)
            .filter(User.role == role, User.is_deleted == False)  # noqa: E712
        )
        total = query.count()
        users = query.offset((page - 1) * page_size).limit(page_size).all()
        return users, total
