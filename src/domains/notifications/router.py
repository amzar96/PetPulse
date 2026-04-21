import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.dependencies import get_current_user
from src.domains.notifications.schemas import NotificationResponse
from src.domains.notifications.service import NotificationService
from src.domains.users.models import User
from src.shared.schemas.response import PaginatedResponse, ResponseModel
from src.utils.db import get_db

router = APIRouter(prefix="/notifications", tags=["notifications"])
logger = logging.getLogger(__name__)


def get_notification_service(db: Session = Depends(get_db)) -> NotificationService:
    return NotificationService(db)


@router.get("", response_model=PaginatedResponse[NotificationResponse])
def list_notifications(
    user: User = Depends(get_current_user),
    service: NotificationService = Depends(get_notification_service),
):
    items = service.list_notifications(user)
    return PaginatedResponse(data=items, total=len(items), page=1, page_size=len(items))


@router.get("/unread-count", response_model=ResponseModel[int])
def unread_count(
    user: User = Depends(get_current_user),
    service: NotificationService = Depends(get_notification_service),
):
    return ResponseModel(data=service.unread_count(user), message="success")


@router.patch("/{notification_id}/read", response_model=ResponseModel[NotificationResponse])
def mark_read(
    notification_id: str,
    user: User = Depends(get_current_user),
    service: NotificationService = Depends(get_notification_service),
):
    notif = service.mark_read(notification_id, user)
    if not notif:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")
    return ResponseModel(data=notif, message="Notification updated successfully")
