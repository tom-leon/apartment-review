"""let visitors post without signing in, and add the switch for it

Revision ID: d9f4b2c7e6a1
Revises: c5a8e2d7b914
Create Date: 2026-12-29 00:00:00.000000

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "d9f4b2c7e6a1"
down_revision: Union[str, Sequence[str], None] = "c5a8e2d7b914"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table("review", schema=None) as batch_op:
        batch_op.alter_column("user_uid", existing_type=sa.Uuid(), nullable=True)

    # Off: anyone can post. On: posting takes a Google sign-in.
    op.execute(
        "INSERT INTO feature_flag (name, enabled) VALUES ('sign_in_to_post', false)"
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.execute("DELETE FROM feature_flag WHERE name = 'sign_in_to_post'")

    # Stops here, changing nothing, while reviews posted without signing in are saved.
    with op.batch_alter_table("review", schema=None) as batch_op:
        batch_op.alter_column("user_uid", existing_type=sa.Uuid(), nullable=False)
