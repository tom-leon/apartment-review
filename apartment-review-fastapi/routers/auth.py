import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from returns.result import Failure, Success

from controllers.auth import (
    current_user,
    delete_account,
    find_or_create_user,
    verify_google_token,
)
from database import db_dependency
from models import User
from rate_limit import limit_sign_ins
from schemas import UserResponse

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post(
    "/auth/google",
    response_model=UserResponse,
    dependencies=[Depends(limit_sign_ins)],
)
def google_sign_in(
    request: Request,
    db: db_dependency,
    claims: Annotated[dict, Depends(verify_google_token)],
):
    """Sign in with the ID token from Google's button; first time creates the user."""
    match find_or_create_user(db, claims):
        case Success(user):
            request.session["user_uid"] = str(user.uid)
            return user
        case Failure(error):
            logger.error("Could not sign in", exc_info=error)
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Sign-in is unavailable right now",
            )


@router.get("/auth/me", response_model=UserResponse)
def me(user: Annotated[User, Depends(current_user)]):
    """The signed-in user, or 401."""
    return user


@router.delete("/auth/me", status_code=status.HTTP_204_NO_CONTENT)
def delete_me(
    request: Request, user: Annotated[User, Depends(current_user)], db: db_dependency
):
    """Delete your account and every review you wrote, for good."""
    match delete_account(db, user):
        case Failure(error):
            logger.error("Could not delete an account", exc_info=error)
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Your account could not be deleted right now",
            )
    request.session.clear()


@router.post("/auth/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(request: Request):
    """End the session; the browser forgets the cookie."""
    request.session.clear()
