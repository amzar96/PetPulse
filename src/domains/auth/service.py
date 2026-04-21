import logging

from sqlalchemy.orm import Session

from src.domains.users.models import User
from src.shared.models.enums import UserRole

logger = logging.getLogger(__name__)


def get_user_by_email_and_role(db: Session, email: str, role: UserRole) -> User | None:
    return (
        db.query(User)
        .filter(
            User.email == email,
            User.role == role,
            User.is_deleted == False,  # noqa: E712
        )
        .first()
    )


def get_or_create_user(db: Session, userinfo: dict[str, str], role: UserRole = UserRole.OWNER) -> User:
    user = get_user_by_email_and_role(db, userinfo["email"], role)
    if user:
        return user

    user = User(
        email=userinfo["email"],
        full_name=userinfo.get("name", ""),
        picture_url=userinfo.get("picture"),
        role=role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    logger.info("created new user", extra={"email": user.email, "role": role.value})
    return user


def get_user_profile(user: User) -> dict[str, str | None]:
    return {
        "id": user.id,
        "email": user.email,
        "name": user.full_name,
        "picture": user.picture_url,
        "role": user.role.value if user.role else None,
        "registered_at": user.created_at.isoformat() if user.created_at else None,
    }
