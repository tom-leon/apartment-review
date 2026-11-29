"""add show post date to review

Revision ID: f8f2efa6d77e
Revises: 27a710cccba1
Create Date: 2026-11-30 00:13:41.349453

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "f8f2efa6d77e"
down_revision: Union[str, Sequence[str], None] = "27a710cccba1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Reviews saved before this get "false": their writers were never asked.
    with op.batch_alter_table("review", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                "show_post_date",
                sa.Boolean(),
                server_default=sa.false(),
                nullable=False,
            )
        )


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table("review", schema=None) as batch_op:
        batch_op.drop_column("show_post_date")
