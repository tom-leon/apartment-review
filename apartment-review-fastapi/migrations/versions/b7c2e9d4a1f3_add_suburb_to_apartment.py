"""add suburb to apartment

Revision ID: b7c2e9d4a1f3
Revises: e1b5c8a2f4d9
Create Date: 2026-12-06 00:00:00.000000

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import sqlmodel


# revision identifiers, used by Alembic.
revision: str = "b7c2e9d4a1f3"
down_revision: Union[str, Sequence[str], None] = "e1b5c8a2f4d9"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table("apartment", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                "suburb", sqlmodel.sql.sqltypes.AutoString(length=100), nullable=True
            )
        )

    # Places saved before this: the suburb is the part of the full address right
    # before the city ("12, Smith Street, Newtown, Sydney, ..."). Where that part
    # is the street, the suburb stays empty and the card shows the city.
    connection = op.get_bind()
    places = connection.execute(
        sa.text(
            "SELECT uid, street, city, display_name FROM apartment "
            "WHERE street IS NOT NULL"
        )
    )
    for uid, street, city, display_name in places.all():
        parts = [part.strip() for part in display_name.split(",")]
        if city not in parts or parts.index(city) == 0:
            continue
        suburb = parts[parts.index(city) - 1]
        if suburb != street:
            connection.execute(
                sa.text("UPDATE apartment SET suburb = :suburb WHERE uid = :uid"),
                {"suburb": suburb[:100], "uid": uid},
            )


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table("apartment", schema=None) as batch_op:
        batch_op.drop_column("suburb")
