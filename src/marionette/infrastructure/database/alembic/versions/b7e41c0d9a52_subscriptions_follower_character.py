"""subscriptions: follower is a character, not a user

Revision ID: b7e41c0d9a52
Revises: c5914aa1e3a1
Create Date: 2026-12-17 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = "b7e41c0d9a52"
down_revision: Union[str, Sequence[str], None] = "c5914aa1e3a1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.alter_column("subscriptions", "follower_id", new_column_name="follower_character_id")


def downgrade() -> None:
    """Downgrade schema."""
    op.alter_column("subscriptions", "follower_character_id", new_column_name="follower_id")
