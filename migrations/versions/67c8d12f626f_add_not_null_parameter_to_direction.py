"""Add not null parameter to direction

Revision ID: 67c8d12f626f
Revises: bfbff3e1ef29
Create Date: 2026-07-19 13:27:26.538700

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '67c8d12f626f'
down_revision: Union[str, Sequence[str], None] = 'bfbff3e1ef29'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table('dictation') as batch_op:
        batch_op.alter_column(
            'direction',
            existing_type=sa.String(),
            nullable=False,
        )


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table('dictation') as batch_op:
        batch_op.alter_column(
            'direction',
            existing_type=sa.String(),
            nullable=True,
        )
