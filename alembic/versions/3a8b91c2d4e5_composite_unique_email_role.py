"""composite unique email role

Revision ID: 3a8b91c2d4e5
Revises: 1f576ae48e47
Create Date: 2026-04-21 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "3a8b91c2d4e5"
down_revision: Union[str, None] = "1f576ae48e47"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_index("ix_petpulsedev_users_email", table_name="users", schema="petpulsedev")
    op.create_index(
        "ix_petpulsedev_users_email",
        "users",
        ["email"],
        schema="petpulsedev",
    )
    op.create_unique_constraint(
        "uq_users_email_role",
        "users",
        ["email", "role"],
        schema="petpulsedev",
    )


def downgrade() -> None:
    op.drop_constraint("uq_users_email_role", "users", schema="petpulsedev")
    op.drop_index("ix_petpulsedev_users_email", table_name="users", schema="petpulsedev")
    op.create_index(
        "ix_petpulsedev_users_email",
        "users",
        ["email"],
        unique=True,
        schema="petpulsedev",
    )
