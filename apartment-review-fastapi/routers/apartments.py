import logging
from datetime import datetime, timedelta
from typing import Annotated, Optional
from uuid import UUID

import requests
from fastapi import APIRouter, Depends, HTTPException, Query, status
from returns.result import Failure, Success

from config import google_maps_api_key
from controllers.apartments import (
    address_words,
    get_or_create_apartment,
    recently_reviewed_apartments,
    reviewed_page_addresses,
)
from controllers.auth import reviewer
from controllers.reviews import get_reviews_for_apartment
from database import db_dependency
from models import User
from rate_limit import limit_picks
from schemas import (
    ApartmentResponse,
    OSMAddressData,
    PickedPlace,
    RecentApartmentResponse,
    RentalResponse,
)

logger = logging.getLogger(__name__)
router = APIRouter()


def get_maps_api_key() -> Optional[str]:
    return google_maps_api_key


# Each pick asks OpenStreetMap once. Twice the daily limit of reviews, so nobody
# writing reviews runs into it; stops one account making us ask the map non-stop.
PICKS_A_DAY = 20
# The same, for everyone who is not signed in added together.
VISITOR_PICKS_A_DAY = 100
# When each person picked an address in the last day; None holds everyone who is not
# signed in. Kept in memory: the app runs as one copy, and a restart only forgets the
# counts.
_picks: dict[Optional[UUID], list[datetime]] = {}


def within_daily_picks(user: Annotated[Optional[User], Depends(reviewer)]) -> None:
    """Refuses a person's 21st picked address in one day. After the visitors' 100th,
    the next one has to sign in."""
    person = user.uid if user else None
    day_ago = datetime.utcnow() - timedelta(days=1)
    picks = [at for at in _picks.get(person, []) if at > day_ago]
    if user and len(picks) >= PICKS_A_DAY:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="You have reached today's limit of addresses. Try again tomorrow",
        )
    if not user and len(picks) >= VISITOR_PICKS_A_DAY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Sign in first"
        )
    _picks[person] = picks + [datetime.utcnow()]


def looked_up_address(picked: PickedPlace) -> OSMAddressData:
    """
    The address OpenStreetMap gives for the picked place.

    The sender only says which place; the words of the address come from the map,
    so nobody can save an address they made up.
    """
    try:
        response = requests.get(
            "https://nominatim.openstreetmap.org/lookup",
            params={
                "osm_ids": f"{picked.osm_type[0].upper()}{picked.osm_id}",
                "format": "json",
                "addressdetails": 1,
                "accept-language": "en",
            },
            # OpenStreetMap asks every app to say who it is.
            headers={"User-Agent": "NoBSRent/1.0 (rental reviews)"},
            timeout=10,
        )
        response.raise_for_status()
        places = response.json()
        # The address search only offers places in Australia.
        if places and places[0]["address"].get("country_code") == "au":
            return OSMAddressData(
                **places[0]["address"],
                **{"class": places[0].get("class")},
                osm_type=places[0]["osm_type"],
                osm_id=places[0]["osm_id"],
                display_name=places[0]["display_name"],
            )
    except (requests.RequestException, KeyError, ValueError) as error:
        logger.error("Could not look up a picked address", exc_info=error)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Addresses are unavailable right now",
        )
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="No such place in Australia on OpenStreetMap",
    )


@router.post(
    "/apartments/from-osm",
    response_model=ApartmentResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(limit_picks), Depends(within_daily_picks)],
)
def apartment_from_osm(
    osm_data: Annotated[OSMAddressData, Depends(looked_up_address)], db: db_dependency
):
    """The apartment at the place picked from the OpenStreetMap search; the first
    pick creates it."""
    apartment, _ = get_or_create_apartment(db, osm_data)
    return apartment


@router.get("/apartments/recent", response_model=list[RecentApartmentResponse])
def recent_apartments(
    db: db_dependency,
    maps_api_key: Annotated[Optional[str], Depends(get_maps_api_key)],
    limit: Annotated[int, Query(ge=1, le=20)] = 10,
):
    """Recently reviewed apartments, for the home page."""
    match recently_reviewed_apartments(db, limit, maps_api_key):
        case Success(apartments):
            return apartments
        case Failure(error):
            logger.error("Could not list recently reviewed apartments", exc_info=error)
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Reviews are unavailable right now",
            )


@router.get("/apartments/search", response_model=list[RecentApartmentResponse])
def search_apartments(
    db: db_dependency,
    maps_api_key: Annotated[Optional[str], Depends(get_maps_api_key)],
    q: Annotated[str, Query(max_length=200)],
    limit: Annotated[int, Query(ge=1, le=20)] = 8,
):
    """Reviewed apartments whose address holds every typed word, for the search bar."""
    words = address_words(q)
    if not words:
        return []
    match recently_reviewed_apartments(db, limit, maps_api_key, words):
        case Success(apartments):
            return apartments
        case Failure(error):
            logger.error("Could not search reviewed apartments", exc_info=error)
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Search is unavailable right now",
            )


@router.get("/apartments/by-slug/{slug}", response_model=RentalResponse)
def rental_page(
    slug: str,
    db: db_dependency,
    maps_api_key: Annotated[Optional[str], Depends(get_maps_api_key)],
):
    """One reviewed rental and all its published reviews, for the rental's own page."""
    match recently_reviewed_apartments(db, 1, maps_api_key, slug=slug):
        case Success([rental]):
            reviews = get_reviews_for_apartment(db, rental.uid).unwrap()
            return RentalResponse(**rental.model_dump(), reviews=reviews)
        case Success(_):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No reviewed rental at this address",
            )
        case Failure(error):
            logger.error("Could not read a rental's page", exc_info=error)
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Reviews are unavailable right now",
            )


@router.get("/apartments/slugs", response_model=list[str])
def rental_page_addresses(db: db_dependency):
    """The page address of every reviewed rental, for the list of pages Google reads."""
    return reviewed_page_addresses(db)
