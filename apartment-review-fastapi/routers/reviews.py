from typing import Annotated, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from returns.result import Failure, Success

from controllers.auth import current_user, reviewer
from database import db_dependency
from models import User
from rate_limit import limit_reviews
from schemas import MyReviewResponse, ReviewCreate, ReviewResponse, ReviewUpdate
from controllers.reviews import (
    ReviewError,
    create_review,
    delete_own_review,
    get_reviews_by_user,
    get_reviews_for_apartment,
    update_own_review,
)

router = APIRouter()

signed_in_user = Annotated[User, Depends(current_user)]

HTTP_ERRORS = {
    ReviewError.NOT_FOUND: (status.HTTP_404_NOT_FOUND, "Review not found"),
    ReviewError.NOT_OWNER: (
        status.HTTP_403_FORBIDDEN,
        "You can only change your own review",
    ),
    ReviewError.NO_APARTMENT: (status.HTTP_404_NOT_FOUND, "Apartment not found"),
    ReviewError.ALREADY_REVIEWED: (
        status.HTTP_409_CONFLICT,
        "You have already reviewed this apartment",
    ),
    ReviewError.TOO_MANY_TODAY: (
        status.HTTP_429_TOO_MANY_REQUESTS,
        "You have reached today's limit of reviews. Try again tomorrow",
    ),
    ReviewError.SIGN_IN_FIRST: (status.HTTP_401_UNAUTHORIZED, "Sign in first"),
}


def review_http_error(error: ReviewError) -> HTTPException:
    """The HTTP error for a review that could not be read, saved or changed"""
    status_code, detail = HTTP_ERRORS[error]
    return HTTPException(status_code=status_code, detail=detail)


@router.post(
    "/reviews",
    response_model=ReviewResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(limit_reviews)],
)
def post_review(
    review_data: ReviewCreate,
    user: Annotated[Optional[User], Depends(reviewer)],
    db: db_dependency,
):
    """Post your review of an apartment. Visitors see it straight away."""
    match create_review(db, user.uid if user else None, review_data):
        case Success(review):
            return review
        case Failure(error):
            raise review_http_error(error)


@router.get("/apartments/{apartment_uid}/reviews", response_model=list[ReviewResponse])
def apartment_reviews(apartment_uid: UUID, db: db_dependency):
    """The published reviews of an apartment, newest first"""
    match get_reviews_for_apartment(db, apartment_uid):
        case Success(reviews):
            return reviews
        case Failure(error):
            raise review_http_error(error)


@router.get("/reviews/mine", response_model=list[MyReviewResponse])
def my_reviews(user: signed_in_user, db: db_dependency):
    """Your own reviews, newest first, each with the address it is about"""
    return [
        MyReviewResponse(
            **ReviewResponse.model_validate(review).model_dump(), address=address
        )
        for review, address in get_reviews_by_user(db, user.uid)
    ]


@router.put("/reviews/{review_uid}", response_model=ReviewResponse)
def update_review(
    review_uid: UUID,
    review_data: ReviewUpdate,
    user: signed_in_user,
    db: db_dependency,
):
    """Replace the text and ratings of your own review; anything left out is cleared."""
    match update_own_review(db, review_uid, user.uid, review_data):
        case Success(review):
            return review
        case Failure(error):
            raise review_http_error(error)


@router.delete("/reviews/{review_uid}", status_code=status.HTTP_204_NO_CONTENT)
def delete_review(review_uid: UUID, user: signed_in_user, db: db_dependency):
    """Delete your own review for good"""
    match delete_own_review(db, review_uid, user.uid):
        case Failure(error):
            raise review_http_error(error)
