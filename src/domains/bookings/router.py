import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.dependencies import get_current_user
from src.domains.bookings.schemas import BookingCreate, BookingResponse, BookingStatusUpdate
from src.domains.bookings.service import BookingService
from src.domains.users.models import User
from src.shared.schemas.response import PaginatedResponse, ResponseModel
from src.utils.db import get_db

router = APIRouter(prefix="/bookings", tags=["bookings"])
logger = logging.getLogger(__name__)


def get_booking_service(db: Session = Depends(get_db)) -> BookingService:
    return BookingService(db)


@router.get("", response_model=PaginatedResponse[BookingResponse])
def list_bookings(
    user: User = Depends(get_current_user),
    service: BookingService = Depends(get_booking_service),
):
    bookings = service.get_bookings_by_owner(user)
    return PaginatedResponse(data=bookings, total=len(bookings), page=1, page_size=len(bookings))


@router.get("/sitter", response_model=PaginatedResponse[BookingResponse])
def list_sitter_bookings(
    user: User = Depends(get_current_user),
    service: BookingService = Depends(get_booking_service),
):
    bookings = service.get_bookings_by_sitter(user)
    return PaginatedResponse(data=bookings, total=len(bookings), page=1, page_size=len(bookings))


@router.get("/{booking_id}", response_model=ResponseModel[BookingResponse])
def get_booking(
    booking_id: str,
    user: User = Depends(get_current_user),
    service: BookingService = Depends(get_booking_service),
):
    booking = service.get_booking_by_id(booking_id, user)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    return ResponseModel(data=booking, message="success")


@router.post("", response_model=ResponseModel[BookingResponse], status_code=status.HTTP_201_CREATED)
def create_booking(
    payload: BookingCreate,
    user: User = Depends(get_current_user),
    service: BookingService = Depends(get_booking_service),
):
    booking = service.create_booking(payload, user)
    return ResponseModel(data=booking, message="Booking created successfully")


@router.patch("/{booking_id}/status", response_model=ResponseModel[BookingResponse])
def update_booking_status(
    booking_id: str,
    payload: BookingStatusUpdate,
    user: User = Depends(get_current_user),
    service: BookingService = Depends(get_booking_service),
):
    try:
        booking = service.update_status(booking_id, payload, user)
        if not booking:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
        return ResponseModel(data=booking, message="Booking status updated successfully")
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete("/{booking_id}", response_model=ResponseModel[None])
def delete_booking(
    booking_id: str,
    user: User = Depends(get_current_user),
    service: BookingService = Depends(get_booking_service),
):
    deleted = service.delete_booking(booking_id, user)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    return ResponseModel(data=None, message="Booking deleted successfully")
