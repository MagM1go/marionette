"""disgise: track webhook posts for editing

Revision ID: f8c3b52d91ae
Revises: e2f7a91c4d38
Create Date: 2026-12-18 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "f8c3b52d91ae"
down_revision: Union[str, Sequence[str], None] = "e2f7a91c4d38"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "disgise_posts",
        sa.Column("message_id", sa.BigInteger(), autoincrement=False, nullable=False),
        sa.Column("disgise_id", sa.BigInteger(), nullable=False),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.ForeignKeyConstraint(["disgise_id"], ["character_disgises.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("message_id"),
    )
    op.create_index("ix_disgise_posts_disgise_id", "disgise_posts", ["disgise_id"])


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index("ix_disgise_posts_disgise_id", table_name="disgise_posts")
    op.drop_table("disgise_posts")
