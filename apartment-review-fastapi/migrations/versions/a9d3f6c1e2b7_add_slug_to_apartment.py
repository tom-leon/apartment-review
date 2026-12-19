"""add slug to apartment

Revision ID: a9d3f6c1e2b7
Revises: b7c2e9d4a1f3
Create Date: 2026-12-20 00:00:00.000000

"""

import re
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import sqlmodel


# revision identifiers, used by Alembic.
revision: str = "a9d3f6c1e2b7"
down_revision: Union[str, Sequence[str], None] = "b7c2e9d4a1f3"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table("apartment", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                "slug", sqlmodel.sql.sqltypes.AutoString(length=255), nullable=True
            )
        )

    # Places saved before this get the address of their own page, made the same
    # way as for a new place: the address in words, without a unit number
    # ("5/12" gives "12"), cut to 200 letters; a second place with the same words
    # gets "-2".
    connection = op.get_bind()
    places = connection.execute(
        sa.text(
            "SELECT uid, house_number, street, suburb, city, state, postcode, "
            "display_name FROM apartment ORDER BY created_at"
        )
    )
    taken = set()
    for uid, house_number, street, suburb, city, state, postcode, full in places.all():
        parts = [house_number, street, suburb or city, state, postcode]
        text = " ".join(part for part in parts if part) if street else full
        found = re.findall(r"[a-z0-9/]+", text.lower())
        words = "-".join(w for w in (part.rsplit("/")[-1] for part in found) if w)
        words = slug = words[:200].strip("-") or "rental"
        number = 1
        while slug in taken:
            number += 1
            slug = f"{words}-{number}"
        taken.add(slug)
        connection.execute(
            sa.text("UPDATE apartment SET slug = :slug WHERE uid = :uid"),
            {"slug": slug, "uid": uid},
        )

    with op.batch_alter_table("apartment", schema=None) as batch_op:
        batch_op.create_index(batch_op.f("ix_apartment_slug"), ["slug"], unique=True)


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table("apartment", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_apartment_slug"))
        batch_op.drop_column("slug")
