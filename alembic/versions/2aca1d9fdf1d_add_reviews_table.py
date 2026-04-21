"""add_reviews_table

Revision ID: 2aca1d9fdf1d
Revises: 1b2c3d4e5f6a
Create Date: 2026-04-21 16:03:27.944419

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = '2aca1d9fdf1d'
down_revision: Union[str, None] = '1b2c3d4e5f6a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'reviews',
        sa.Column('booking_id', sa.String(), nullable=False),
        sa.Column('owner_id', sa.String(), nullable=False),
        sa.Column('sitter_id', sa.String(), nullable=False),
        sa.Column('rating', sa.Integer(), nullable=False),
        sa.Column('comment', sa.String(), nullable=True),
        sa.Column('tip_amount', sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('created_by', sa.String(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_by', sa.String(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.Column('is_deleted', sa.Boolean(), nullable=False),
        sa.ForeignKeyConstraint(['booking_id'], ['petpulsedev.bookings.id']),
        sa.ForeignKeyConstraint(['owner_id'], ['petpulsedev.users.id']),
        sa.ForeignKeyConstraint(['sitter_id'], ['petpulsedev.users.id']),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('booking_id', name='uq_reviews_booking_id'),
        schema='petpulsedev',
    )
    op.create_index(op.f('ix_petpulsedev_reviews_id'), 'reviews', ['id'], unique=False, schema='petpulsedev')


def downgrade() -> None:
    op.drop_index(op.f('ix_petpulsedev_reviews_id'), table_name='reviews', schema='petpulsedev')
    op.drop_table('reviews', schema='petpulsedev')
