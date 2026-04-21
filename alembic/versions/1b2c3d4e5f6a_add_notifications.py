"""add notifications

Revision ID: 1b2c3d4e5f6a
Revises: 07f53476a76a
Create Date: 2026-04-21 00:00:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "1b2c3d4e5f6a"
down_revision: Union[str, None] = "3a8b91c2d4e5"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "notifications",
        sa.Column("user_id", sa.String(), nullable=False),
        sa.Column("title", sa.String(), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("link", sa.String(), nullable=True),
        sa.Column("is_read", sa.Boolean(), nullable=False),
        sa.Column("read_at", sa.DateTime(), nullable=True),
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("created_by", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_by", sa.String(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.Column("is_deleted", sa.Boolean(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["petpulsedev.users.id"]),
        sa.PrimaryKeyConstraint("id"),
        schema="petpulsedev",
    )
    op.create_index(op.f("ix_petpulsedev_notifications_id"), "notifications", ["id"], unique=False, schema="petpulsedev")
    op.create_index(op.f("ix_petpulsedev_notifications_user_id"), "notifications", ["user_id"], unique=False, schema="petpulsedev")


def downgrade() -> None:
    op.drop_index(op.f("ix_petpulsedev_notifications_user_id"), table_name="notifications", schema="petpulsedev")
    op.drop_index(op.f("ix_petpulsedev_notifications_id"), table_name="notifications", schema="petpulsedev")
    op.drop_table("notifications", schema="petpulsedev")
