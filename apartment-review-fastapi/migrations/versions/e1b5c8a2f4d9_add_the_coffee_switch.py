"""add the coffee switch, off

Revision ID: e1b5c8a2f4d9
Revises: d4e7a91f3b68
Create Date: 2026-12-05 00:00:00.000000

"""

from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = "e1b5c8a2f4d9"
down_revision: Union[str, Sequence[str], None] = "d4e7a91f3b68"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute("INSERT INTO feature_flag (name, enabled) VALUES ('coffee', false)")


def downgrade() -> None:
    """Downgrade schema."""
    op.execute("DELETE FROM feature_flag WHERE name = 'coffee'")
