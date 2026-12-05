import logging

from fastapi import APIRouter, HTTPException, status
from returns.result import Failure, Success

from controllers.features import switched_on_features
from database import db_dependency

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/features", response_model=list[str])
async def features(db: db_dependency):
    """Names of the switched-on features, so the site knows what to show."""
    match switched_on_features(db):
        case Success(names):
            return names
        case Failure(error):
            logger.error("Could not list the switched-on features", exc_info=error)
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Features are unavailable right now",
            )
