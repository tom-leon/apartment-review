import re
from returns.result import safe
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from models import Apartment, Review
from controllers.photos import street_view_photo_url
from schemas import OSMAddressData, RecentApartmentResponse
from typing import Optional, Sequence, Tuple
from uuid import UUID


def get_or_create_apartment(
    db: Session, osm_data: OSMAddressData
) -> Tuple[Apartment, bool]:
    """
    Get an existing apartment or create a new one based on OSM address data.

    Args:
        db: Database session
        osm_data: Address data from OpenStreetMap/Nominatim

    Returns:
        Tuple of (Apartment, created) where created is True if a new apartment
        was created
    """
    # Normalize address components for lookup
    city = osm_data.get_city()
    country_code = (osm_data.country_code or "").upper()

    # Try to find existing apartment by normalized address
    existing = (
        db.query(Apartment)
        .filter(
            Apartment.street == osm_data.street,
            Apartment.house_number == osm_data.house_number,
            Apartment.city == city,
            Apartment.postcode == osm_data.postcode,
            Apartment.country_code == country_code,
        )
        .first()
    )

    if existing:
        return existing, False

    # Create new apartment
    apartment = Apartment(
        osm_type=osm_data.osm_type,
        osm_id=osm_data.osm_id,
        osm_class=osm_data.osm_class,
        street=osm_data.street,
        house_number=osm_data.house_number,
        suburb=osm_data.suburb,
        city=city,
        state=osm_data.state,
        postcode=osm_data.postcode,
        country=osm_data.country or "Unknown",
        country_code=country_code,
        display_name=osm_data.display_name,
    )

    try:
        db.add(apartment)
        db.commit()
        db.refresh(apartment)
        return apartment, True
    except IntegrityError:
        # Race condition: another request created the same apartment
        db.rollback()
        existing = (
            db.query(Apartment)
            .filter(
                Apartment.street == osm_data.street,
                Apartment.house_number == osm_data.house_number,
                Apartment.city == city,
                Apartment.postcode == osm_data.postcode,
                Apartment.country_code == country_code,
            )
            .first()
        )
        return existing, False


def get_apartment_by_id(db: Session, apartment_uid: UUID) -> Optional[Apartment]:
    """Get an apartment by its UID"""
    return db.query(Apartment).filter(Apartment.uid == apartment_uid).first()


def calculate_apartment_average_rating(
    db: Session, apartment_uid: UUID
) -> Optional[float]:
    """Calculate the average rating for an apartment"""
    from sqlalchemy import func

    result = (
        db.query(func.avg(Review.rating))
        .filter(Review.apartment_uid == apartment_uid)
        .scalar()
    )

    return float(result) if result else None


def _overall_score(rating_averages: list) -> Optional[int]:
    """One 0–100 score from the per-rating averages; None if nobody rated anything."""
    given = [float(average) for average in rating_averages if average is not None]
    return round(sum(given) / len(given)) if given else None


# Short forms people type for a longer word in a saved address. Only the ones that
# are not already part of their full word: "st" is in "Street", "vic" in "Victoria".
_FULL_WORDS = {
    "rd": "road",
    "pde": "parade",
    "hwy": "highway",
    "tce": "terrace",
    "ct": "court",
    "ln": "lane",
    "blvd": "boulevard",
    "mt": "mount",
    "nsw": "new south wales",
    "qld": "queensland",
    "wa": "western australia",
    "sa": "south australia",
    "act": "australian capital territory",
    "nt": "northern territory",
}


def address_words(typed: str) -> list[str]:
    """
    The words to look for in saved addresses: lower case, letters and digits only.

    A unit number in front of the street number is left out: "5/12" gives "12".
    """
    parts = re.findall(r"[a-z0-9/]+", typed.lower())
    return [word for word in (part.rsplit("/")[-1] for part in parts) if word]


def _in_address(word: str):
    """Addresses that hold the word as typed, or the full word it is short for."""
    spellings = {word, _FULL_WORDS.get(word, word)}
    return or_(*(Apartment.display_name.icontains(spelling) for spelling in spellings))


@safe(exceptions=(SQLAlchemyError,))
def recently_reviewed_apartments(
    db: Session, limit: int, maps_api_key: Optional[str], words: Sequence[str] = ()
) -> list[RecentApartmentResponse]:
    """
    Apartments with a published review, most recently reviewed first.

    With words, only the apartments whose saved address holds every word.
    Counts, scores and the quoted text come from published reviews only.
    Returns Success(list), or Failure(error) when the database can't be read.
    """
    published = Review.status == "published"
    newest_review_text = (
        select(Review.content)
        .where(Review.apartment_uid == Apartment.uid, published)
        .order_by(Review.created_at.desc())
        .limit(1)
        .correlate(Apartment)
        .scalar_subquery()
    )
    rows = (
        db.query(
            Apartment,
            func.count(Review.uid),
            newest_review_text,
            func.avg(Review.landlord_rating),
            func.avg(Review.location_rating),
            func.avg(Review.condition_rating),
            func.avg(Review.quietness_rating),
        )
        .join(Review, Review.apartment_uid == Apartment.uid)
        .filter(published, *(_in_address(word) for word in words))
        .group_by(Apartment.uid)
        .order_by(func.max(Review.created_at).desc())
        .limit(limit)
        .all()
    )

    return [
        RecentApartmentResponse(
            uid=apartment.uid,
            house_number=apartment.house_number,
            street=apartment.street,
            suburb=apartment.suburb,
            city=apartment.city,
            state=apartment.state,
            postcode=apartment.postcode,
            display_name=apartment.display_name,
            review_count=review_count,
            average_score=_overall_score(averages),
            latest_review_text=latest_review_text,
            photo_url=street_view_photo_url(apartment.display_name, maps_api_key),
        )
        for apartment, review_count, latest_review_text, *averages in rows
    ]
