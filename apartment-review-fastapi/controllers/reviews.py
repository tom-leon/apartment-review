from datetime import datetime, timedelta
from enum import Enum
from returns.result import Failure, Result, Success
from sqlalchemy.orm import Session
from models import Apartment, Review
from schemas import ReviewCreate, ReviewUpdate
from typing import Optional
from uuid import UUID
from controllers.apartments import get_apartment_by_id


def get_user_review_for_apartment(
    db: Session, apartment_uid: UUID, user_uid: UUID
) -> Optional[Review]:
    """Check if a user has already reviewed a specific apartment"""
    return (
        db.query(Review)
        .filter(Review.apartment_uid == apartment_uid, Review.user_uid == user_uid)
        .first()
    )


class ReviewError(Enum):
    """Why a review could not be read, saved or changed"""

    NOT_FOUND = "not_found"
    NOT_OWNER = "not_owner"
    NO_APARTMENT = "no_apartment"
    ALREADY_REVIEWED = "already_reviewed"
    TOO_MANY_TODAY = "too_many_today"
    SIGN_IN_FIRST = "sign_in_first"


# Far more than a tenant writes in a day; stops one account filling the site with junk.
REVIEWS_A_DAY = 10
# For everyone who is not signed in, added together: they cannot be told apart. After
# that, visitors have to sign in to post until the next day.
VISITOR_REVIEWS_A_DAY = 50


def create_review(
    db: Session, user_uid: Optional[UUID], review_data: ReviewCreate
) -> Result[Review, ReviewError]:
    """Save a new review, one per signed-in person per apartment; visitors see it at
    once. No user_uid: whoever wrote it is not signed in"""
    if get_apartment_by_id(db, review_data.apartment_uid) is None:
        return Failure(ReviewError.NO_APARTMENT)
    if user_uid and get_user_review_for_apartment(
        db, review_data.apartment_uid, user_uid
    ):
        return Failure(ReviewError.ALREADY_REVIEWED)
    posted_today = (
        db.query(Review)
        .filter(
            Review.user_uid == user_uid,
            Review.created_at > datetime.utcnow() - timedelta(days=1),
        )
        .count()
    )
    if user_uid and posted_today >= REVIEWS_A_DAY:
        return Failure(ReviewError.TOO_MANY_TODAY)
    if not user_uid and posted_today >= VISITOR_REVIEWS_A_DAY:
        return Failure(ReviewError.SIGN_IN_FIRST)
    review = Review(user_uid=user_uid, **review_data.model_dump())
    db.add(review)
    db.commit()
    db.refresh(review)
    return Success(review)


def get_reviews_for_apartment(
    db: Session, apartment_uid: UUID, limit: int = 100
) -> Result[list[Review], ReviewError]:
    """The published reviews of an apartment, newest first"""
    if get_apartment_by_id(db, apartment_uid) is None:
        return Failure(ReviewError.NO_APARTMENT)
    return Success(
        db.query(Review)
        .filter(Review.apartment_uid == apartment_uid, Review.status == "published")
        .order_by(Review.created_at.desc())
        .limit(limit)
        .all()
    )


def get_reviews_by_user(db: Session, user_uid: UUID) -> list[tuple[Review, str]]:
    """Every review a user wrote, newest first, each with its apartment's address"""
    return (
        db.query(Review, Apartment.display_name)
        .join(Apartment, Apartment.uid == Review.apartment_uid)
        .filter(Review.user_uid == user_uid)
        .order_by(Review.created_at.desc())
        .all()
    )


def get_own_review(
    db: Session, review_uid: UUID, user_uid: UUID
) -> Result[Review, ReviewError]:
    """Get a review, but only for the user who wrote it"""
    review = db.query(Review).filter(Review.uid == review_uid).first()
    if review is None:
        return Failure(ReviewError.NOT_FOUND)
    if review.user_uid != user_uid:
        return Failure(ReviewError.NOT_OWNER)
    return Success(review)


def update_own_review(
    db: Session, review_uid: UUID, user_uid: UUID, changes: ReviewUpdate
) -> Result[Review, ReviewError]:
    """Replace the text and ratings of a review; anything left out is cleared"""

    def save(review: Review) -> Review:
        for field, value in changes.model_dump().items():
            setattr(review, field, value)
        review.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(review)
        return review

    return get_own_review(db, review_uid, user_uid).map(save)


def delete_own_review(
    db: Session, review_uid: UUID, user_uid: UUID
) -> Result[None, ReviewError]:
    """Delete a review for good, for the user who wrote it"""

    def remove(review: Review) -> None:
        db.delete(review)
        db.commit()

    return get_own_review(db, review_uid, user_uid).map(remove)
