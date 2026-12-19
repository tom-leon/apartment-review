import re
from itertools import count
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

    def saved() -> Optional[Apartment]:
        """The apartment already saved at this address, if there is one"""
        return (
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

    existing = saved()
    if existing:
        # Saved before rental pages, or while they were being switched on.
        if existing.slug is None:
            existing.slug = page_address(db, existing)
            db.commit()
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

    # Two requests at the same moment can save the same address, or two addresses
    # that give the same page address. The database lets only one through; the
    # other finds the saved apartment, or picks the next free page address.
    for last_try in (False, False, True):
        apartment.slug = page_address(db, apartment)
        try:
            db.add(apartment)
            db.commit()
            db.refresh(apartment)
            return apartment, True
        except IntegrityError:
            db.rollback()
            existing = saved()
            if existing:
                return existing, False
            if last_try:
                raise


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


def page_address(db: Session, apartment: Apartment) -> str:
    """
    The address in words, for the address of the rental's own page:
    "12-smith-street-fitzroy-victoria-3065".

    A second place whose address gives the same words gets "-2" on the end.
    """
    parts = (
        [
            apartment.house_number,
            apartment.street,
            apartment.suburb or apartment.city,
            apartment.state,
            apartment.postcode,
        ]
        if apartment.street
        else [apartment.display_name]
    )
    words = "-".join(address_words(" ".join(part for part in parts if part)))
    # Cut to fit the column, with room left for a number on the end.
    words = words[:200].strip("-") or "rental"
    taken = set(
        db.scalars(select(Apartment.slug).where(Apartment.slug.startswith(words)))
    )
    numbered = (f"{words}-{number}" for number in count(2))
    return words if words not in taken else next(s for s in numbered if s not in taken)


def _in_address(word: str):
    """Addresses that hold the word as typed, or the full word it is short for."""
    spellings = {word, _FULL_WORDS.get(word, word)}
    return or_(*(Apartment.display_name.icontains(spelling) for spelling in spellings))


@safe(exceptions=(SQLAlchemyError,))
def recently_reviewed_apartments(
    db: Session,
    limit: int,
    maps_api_key: Optional[str],
    words: Sequence[str] = (),
    slug: Optional[str] = None,
) -> list[RecentApartmentResponse]:
    """
    Apartments with a published review, most recently reviewed first.

    With words, only the apartments whose saved address holds every word.
    With slug, only the apartment whose own page has that address.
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
        .filter(Apartment.slug == slug if slug else True)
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
            slug=apartment.slug,
            review_count=review_count,
            average_score=_overall_score(averages),
            latest_review_text=latest_review_text,
            photo_url=street_view_photo_url(apartment.display_name, maps_api_key),
        )
        for apartment, review_count, latest_review_text, *averages in rows
    ]


def reviewed_page_addresses(db: Session) -> list[str]:
    """The page address of every apartment with a published review, in A to Z order.
    Only the words: no dates, no review text."""
    return list(
        db.scalars(
            select(Apartment.slug)
            .where(Apartment.slug.is_not(None))
            .where(
                select(Review.uid)
                .where(Review.apartment_uid == Apartment.uid)
                .where(Review.status == "published")
                .exists()
            )
            .order_by(Apartment.slug)
        )
    )
