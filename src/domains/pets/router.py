import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.dependencies import get_current_user
from src.domains.pets.schemas import PetCreate, PetResponse, PetUpdate
from src.domains.pets.service import PetService
from src.domains.users.models import User
from src.shared.schemas.response import PaginatedResponse, ResponseModel
from src.utils.db import get_db

router = APIRouter(prefix="/pets", tags=["pets"])
logger = logging.getLogger(__name__)


def get_pet_service(db: Session = Depends(get_db)) -> PetService:
    return PetService(db)


@router.get("", response_model=PaginatedResponse[PetResponse])
def list_pets(
    user: User = Depends(get_current_user),
    service: PetService = Depends(get_pet_service),
):
    pets = service.get_pets_by_owner(user)
    return PaginatedResponse(data=pets, total=len(pets), page=1, page_size=len(pets))


@router.get("/{pet_id}", response_model=ResponseModel[PetResponse])
def get_pet(
    pet_id: str,
    user: User = Depends(get_current_user),
    service: PetService = Depends(get_pet_service),
):
    pet = service.get_pet_by_id(pet_id, user)
    if not pet:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pet not found")
    return ResponseModel(data=pet, message="success")


@router.post("", response_model=ResponseModel[PetResponse], status_code=status.HTTP_201_CREATED)
def create_pet(
    payload: PetCreate,
    user: User = Depends(get_current_user),
    service: PetService = Depends(get_pet_service),
):
    try:
        pet = service.create_pet(payload, user)
        return ResponseModel(data=pet, message="Pet created successfully")
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.put("/{pet_id}", response_model=ResponseModel[PetResponse])
def update_pet(
    pet_id: str,
    payload: PetUpdate,
    user: User = Depends(get_current_user),
    service: PetService = Depends(get_pet_service),
):
    pet = service.update_pet(pet_id, payload, user)
    if not pet:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pet not found")
    return ResponseModel(data=pet, message="Pet updated successfully")


@router.delete("/{pet_id}", response_model=ResponseModel[None])
def delete_pet(
    pet_id: str,
    user: User = Depends(get_current_user),
    service: PetService = Depends(get_pet_service),
):
    deleted = service.delete_pet(pet_id, user)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pet not found")
    return ResponseModel(data=None, message="Pet deleted successfully")
