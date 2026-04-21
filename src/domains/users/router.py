import logging

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.dependencies import get_current_user
from src.domains.users.models import User
from src.domains.users.schemas import UserResponse, UserUpdate
from src.domains.users.service import UserService
from src.shared.models.enums import UserRole
from src.shared.schemas.response import PaginatedResponse, ResponseModel
from src.utils.db import get_db

router = APIRouter(prefix="/users", tags=["users"])
logger = logging.getLogger(__name__)


def get_user_service(db: Session = Depends(get_db)) -> UserService:
    return UserService(db)


@router.get("/me", response_model=ResponseModel[UserResponse])
def get_me(
    user: User = Depends(get_current_user),
):
    return ResponseModel(data=user, message="success")


@router.put("/me", response_model=ResponseModel[UserResponse])
def update_me(
    payload: UserUpdate,
    user: User = Depends(get_current_user),
    service: UserService = Depends(get_user_service),
):
    updated = service.update_user(user, payload)
    return ResponseModel(data=updated, message="Profile updated successfully")


@router.get("/sitters", response_model=PaginatedResponse[UserResponse])
def list_sitters(
    page: int = 1,
    page_size: int = 20,
    service: UserService = Depends(get_user_service),
):
    sitters, total = service.list_by_role(UserRole.SITTER, page, page_size)
    return PaginatedResponse(data=sitters, total=total, page=page, page_size=page_size)
