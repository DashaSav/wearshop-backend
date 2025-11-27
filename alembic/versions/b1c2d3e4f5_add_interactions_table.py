"""Add user_product_interactions table

Revision ID: b1c2d3e4f5
Revises: f0a66f6768ef
Create Date: 2025-11-19 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'b1c2d3e4f5'
down_revision = 'f0a66f6768ef'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'user_product_interactions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('product_id', sa.Integer(), nullable=False),
        sa.Column('event_type', sa.String(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_user_product_interactions_user_id'), 'user_product_interactions', ['user_id'], unique=False)
    op.create_index(op.f('ix_user_product_interactions_product_id'), 'user_product_interactions', ['product_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_user_product_interactions_product_id'), table_name='user_product_interactions')
    op.drop_index(op.f('ix_user_product_interactions_user_id'), table_name='user_product_interactions')
    op.drop_table('user_product_interactions')
