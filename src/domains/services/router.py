import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.dependencies import get_current_user
from src.domains.services.schemas import ServiceCreate, ServiceResponse, ServiceUpdate
from src.domains.services.service import SitterServiceService
from src.domains.users.models import User
from src.shared.schemas.response import PaginatedResponse, ResponseModel
from src.utils.db import get_db

router = APIRouter(prefix="/services", tags=["services"])
logger = logging.getLogger(__name__)


def get_sitter_service_service(db: Session = Depends(get_db)) -> SitterServiceService:
    return SitterServiceService(db)


@router.get("", response_model=PaginatedResponse[ServiceResponse])
def list_my_services(
    user: User = Depends(get_current_user),
    service: SitterServiceService = Depends(get_sitter_service_service),
):
    services = service.get_services_by_sitter(user)
    return PaginatedResponse(data=services, total=len(services), page=1, page_size=len(services))


@router.get("/sitter/{sitter_id}", response_model=PaginatedResponse[ServiceResponse])
def list_sitter_services(
    sitter_id: str,
    service: SitterServiceService = Depends(get_sitter_service_service),
):
    services = service.get_services_by_sitter_id(sitter_id)
    return PaginatedResponse(data=services, total=len(services), page=1, page_size=len(services))


@router.get("/{service_id}", response_model=ResponseModel[ServiceResponse])
def get_service(
    service_id: str,
    user: User = Depends(get_current_user),
    service: SitterServiceService = Depends(get_sitter_service_service),
):
    sitter_service = service.get_service_by_id(service_id, user)
    if not sitter_service:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Service not found")
    return ResponseModel(data=sitter_service, message="success")


@router.post("", response_model=ResponseModel[ServiceResponse], status_code=status.HTTP_201_CREATED)
def create_service(
    payload: ServiceCreate,
    user: User = Depends(get_current_user),
    service: SitterServiceService = Depends(get_sitter_service_service),
):
    sitter_service = service.create_service(payload, user)
    return ResponseModel(data=sitter_service, message="Service created successfully")


@router.put("/{service_id}", response_model=ResponseModel[ServiceResponse])
def update_service(
    service_id: str,
    payload: ServiceUpdate,
    user: User = Depends(get_current_user),
    service: SitterServiceService = Depends(get_sitter_service_service),
):
    sitter_service = service.update_service(service_id, payload, user)
    if not sitter_service:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Service not found")
    return ResponseModel(data=sitter_service, message="Service updated successfully")


@router.delete("/{service_id}", response_model=ResponseModel[None])
def delete_service(
    service_id: str,
    user: User = Depends(get_current_user),
    service: SitterServiceService = Depends(get_sitter_service_service),
):
    deleted = service.delete_service(service_id, user)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Service not found")
    return ResponseModel(data=None, message="Service deleted successfully")
