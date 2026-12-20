"""drop doubled review indexes and unused columns

Revision ID: c5a8e2d7b914
Revises: a9d3f6c1e2b7
Create Date: 2026-12-20 00:00:00.000000

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import sqlmodel


# revision identifiers, used by Alembic.
revision: str = "c5a8e2d7b914"
down_revision: Union[str, Sequence[str], None] = "a9d3f6c1e2b7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table("review", schema=None) as batch_op:
        batch_op.drop_index("idx_review_apartment")
        batch_op.drop_index("idx_review_user")
        batch_op.drop_index(batch_op.f("ix_review_uid"))
        batch_op.drop_column("title")

    with op.batch_alter_table("user", schema=None) as batch_op:
        batch_op.drop_column("is_active")


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table("user", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                "is_active", sa.Boolean(), server_default=sa.true(), nullable=False
            )
        )

    with op.batch_alter_table("review", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                "title", sqlmodel.sql.sqltypes.AutoString(length=255), nullable=True
            )
        )
        batch_op.create_index(batch_op.f("ix_review_uid"), ["uid"], unique=False)
        batch_op.create_index("idx_review_user", ["user_uid"], unique=False)
        batch_op.create_index("idx_review_apartment", ["apartment_uid"], unique=False)
