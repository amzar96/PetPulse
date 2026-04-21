import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.dependencies import get_current_user
from src.domains.reviews.schemas import ReviewCreate, ReviewResponse
from src.domains.reviews.service import ReviewService
from src.domains.users.models import User
from src.shared.schemas.response import PaginatedResponse, ResponseModel
from src.utils.db import get_db

router = APIRouter(prefix="/reviews", tags=["reviews"])
logger = logging.getLogger(__name__)


def get_review_service(db: Session = Depends(get_db)) -> ReviewService:
    return ReviewService(db)


@router.post("", response_model=ResponseModel[ReviewResponse], status_code=status.HTTP_201_CREATED)
def create_review(
    payload: ReviewCreate,
    user: User = Depends(get_current_user),
    service: ReviewService = Depends(get_review_service),
):
    try:
        review = service.create_review(payload, user)
        return ResponseModel(data=review, message="Review submitted successfully")
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/sitter/{sitter_id}", response_model=PaginatedResponse[ReviewResponse])
def get_sitter_reviews(
    sitter_id: str,
    service: ReviewService = Depends(get_review_service),
):
    reviews = service.get_reviews_by_sitter(sitter_id)
    return PaginatedResponse(data=reviews, total=len(reviews), page=1, page_size=len(reviews))
