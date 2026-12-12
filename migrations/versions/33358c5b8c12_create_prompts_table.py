"""create prompts table

Revision ID: 33358c5b8c12
Revises: 88a79d81e531
Create Date: 2026-12-10 20:02:07.892068

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '33358c5b8c12'
down_revision: Union[str, Sequence[str], None] = '88a79d81e531'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.create_table(
        'prompts',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_input', sa.String(), nullable=False),
        sa.Column('bot_response', sa.String(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )


def downgrade():
    op.drop_table('prompts')
