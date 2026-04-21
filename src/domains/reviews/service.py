import logging

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.domains.bookings.models import Booking
from src.domains.reviews.models import Review
from src.domains.reviews.schemas import ReviewCreate
from src.domains.users.models import User
from src.shared.models.enums import BookingStatus

logger = logging.getLogger(__name__)


class ReviewService:
    def __init__(self, db: Session):
        self.db = db

    def create_review(self, payload: ReviewCreate, user: User) -> Review:
        booking = (
            self.db.query(Booking)
            .filter(
                Booking.id == payload.booking_id,
                Booking.owner_id == user.id,
                Booking.is_deleted == False,  # noqa: E712
            )
            .first()
        )
        if not booking:
            raise ValueError("Booking not found or you are not the owner")
        if booking.status != BookingStatus.COMPLETED:
            raise ValueError("Can only review completed bookings")

        existing = self.db.query(Review).filter(Review.booking_id == payload.booking_id).first()
        if existing:
            raise ValueError("Review already submitted for this booking")

        review = Review(
            booking_id=payload.booking_id,
            owner_id=user.id,
            sitter_id=booking.sitter_id,
            rating=payload.rating,
            comment=payload.comment,
            tip_amount=payload.tip_amount,
        )
        try:
            self.db.add(review)
            self.db.commit()
            self.db.refresh(review)
        except IntegrityError:
            self.db.rollback()
            raise ValueError("Review already submitted for this booking")

        logger.info("review created", extra={"review_id": review.id, "booking_id": payload.booking_id})
        return review

    def get_reviews_by_sitter(self, sitter_id: str) -> list[Review]:
        return (
            self.db.query(Review)
            .filter(Review.sitter_id == sitter_id)
            .order_by(Review.created_at.desc())
            .all()
        )
