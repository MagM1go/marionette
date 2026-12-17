"""disgise: user masks and per-channel webhooks

Revision ID: e2f7a91c4d38
Revises: b7e41c0d9a52
Create Date: 2026-12-17 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "e2f7a91c4d38"
down_revision: Union[str, Sequence[str], None] = "b7e41c0d9a52"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "character_disgises",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("character_id", sa.BigInteger(), nullable=True),
        sa.Column("character_name", sa.String(length=255), nullable=False),
        sa.Column("character_icon_url", sa.String(length=255), nullable=True),
        sa.Column("message_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("ic_trigger", sa.String(length=255), nullable=False),
        sa.ForeignKeyConstraint(["character_id"], ["characters.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "ic_trigger", name="uq_disgises_user_trigger"),
    )
    op.create_index("ix_character_disgises_user_id", "character_disgises", ["user_id"])
    op.create_table(
        "disgise_webhooks",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("url", sa.String(length=255), nullable=False),
        sa.Column("channel_id", sa.BigInteger(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("channel_id", name="uq_disgise_webhooks_channel_id"),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("disgise_webhooks")
    op.drop_index("ix_character_disgises_user_id", table_name="character_disgises")
    op.drop_table("character_disgises")
