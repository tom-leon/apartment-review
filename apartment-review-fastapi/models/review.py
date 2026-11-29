from sqlmodel import SQLModel, Field, Index
from sqlalchemy import UniqueConstraint, false
from uuid import UUID, uuid4
from datetime import date, datetime, timezone
from typing import Optional
from zoneinfo import ZoneInfo


class Review(SQLModel, table=True):
    __tablename__ = "review"
    __table_args__ = (
        UniqueConstraint("apartment_uid", "user_uid", name="uq_review_apartment_user"),
        Index("idx_review_apartment", "apartment_uid"),
        Index("idx_review_user", "user_uid"),
    )

    uid: UUID = Field(default_factory=uuid4, primary_key=True, index=True)
    apartment_uid: UUID = Field(
        foreign_key="apartment.uid", index=True, description="Reference to apartment"
    )
    user_uid: UUID = Field(
        foreign_key="user.uid",
        index=True,
        description="Reference to user who wrote the review",
    )

    # Review content
    title: Optional[str] = Field(
        default=None, max_length=255, description="Review title/summary"
    )
    content: Optional[str] = Field(default=None, description="Detailed review text")
    unit_number: Optional[str] = Field(
        default=None,
        max_length=20,
        description="The reviewer's unit in the building; never shown to visitors",
    )

    # Category-specific ratings (optional)
    landlord_rating: Optional[int] = Field(
        default=None, ge=0, le=100, description="Landlord/management rating, 0 to 100"
    )
    location_rating: Optional[int] = Field(
        default=None, ge=0, le=100, description="Location rating, 0 to 100"
    )
    condition_rating: Optional[int] = Field(
        default=None, ge=0, le=100, description="Apartment condition rating, 0 to 100"
    )
    quietness_rating: Optional[int] = Field(
        default=None, ge=0, le=100, description="Quietness rating, 0 to 100"
    )

    # Only published reviews are shown to visitors. A new review is published at
    # once; "pending" and "rejected" are for checking reviews, which is not built yet.
    status: str = Field(
        default="published",
        max_length=20,
        description="pending, published or rejected",
    )

    # The writer's own choice, made when posting. Without it visitors get no date.
    show_post_date: bool = Field(
        default=False,
        sa_column_kwargs={"server_default": false()},
        description="Whether visitors may see the day the review was posted",
    )

    # Metadata
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    @property
    def posted_on(self) -> Optional[date]:
        """The day the review was posted, on Sydney's calendar, when its writer
        chose to show it. Visitors never get the time of day."""
        if not self.show_post_date:
            return None
        utc = self.created_at.replace(tzinfo=timezone.utc)
        return utc.astimezone(ZoneInfo("Australia/Sydney")).date()
