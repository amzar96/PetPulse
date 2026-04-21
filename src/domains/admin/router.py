from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.dependencies import get_current_user
from src.domains.bookings.schemas import BookingResponse
from src.domains.bookings.models import Booking
from src.domains.notifications.models import Notification
from src.domains.notifications.schemas import NotificationResponse
from src.domains.users.models import User
from src.domains.users.service import UserService
from src.domains.users.schemas import UserResponse
from src.shared.models.enums import UserRole
from src.shared.schemas.response import PaginatedResponse
from src.utils.db import get_db

router = APIRouter(prefix="/admin", tags=["admin"])


class UpdateUserRoleRequest(BaseModel):
    role: UserRole


def admin_user(user: User = Depends(get_current_user)) -> User:
    if getattr(user, "role", None) is None or user.role.value != "ADMIN":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
    return user


@router.get("/users", response_model=PaginatedResponse[UserResponse])
def list_users(
    _: User = Depends(admin_user),
    db: Session = Depends(get_db),
):
    items = db.query(User).filter(User.is_deleted == False).order_by(User.created_at.desc()).all()  # noqa: E712
    return PaginatedResponse(data=items, total=len(items), page=1, page_size=len(items))


@router.get("/bookings", response_model=PaginatedResponse[BookingResponse])
def list_bookings(
    _: User = Depends(admin_user),
    db: Session = Depends(get_db),
):
    items = db.query(Booking).filter(Booking.is_deleted == False).order_by(Booking.created_at.desc()).all()  # noqa: E712
    return PaginatedResponse(data=items, total=len(items), page=1, page_size=len(items))


@router.get("/notifications", response_model=PaginatedResponse[NotificationResponse])
def list_notifications(
    _: User = Depends(admin_user),
    db: Session = Depends(get_db),
):
    items = db.query(Notification).filter(Notification.is_deleted == False).order_by(Notification.created_at.desc()).all()  # noqa: E712
    return PaginatedResponse(data=items, total=len(items), page=1, page_size=len(items))


@router.patch("/users/{user_id}/role", response_model=UserResponse)
def update_user_role(
    user_id: str,
    payload: UpdateUserRoleRequest,
    _: User = Depends(admin_user),
    db: Session = Depends(get_db),
):
    user_service = UserService(db)
    user = user_service.get_user_by_id(user_id)
    if not user or user.is_deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    if user.role == payload.role:
        return user

    duplicate = db.query(User).filter(User.email == user.email, User.role == payload.role, User.is_deleted == False).first()  # noqa: E712
    if duplicate and duplicate.id != user.id:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email and role already exists",
        )

    user.role = payload.role
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
