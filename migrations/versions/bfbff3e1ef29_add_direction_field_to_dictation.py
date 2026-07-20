"""Add direction field to dictation

Revision ID: bfbff3e1ef29
Revises:
Create Date: 2026-07-19 11:54:14.622162

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

from src.models.dictation import DictationDirection

# revision identifiers, used by Alembic.
revision: str = "bfbff3e1ef29"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table("dictation") as batch_op:
        direction_enum = sa.Enum(
            DictationDirection,
            name="dictation_direction",
            create_type=False,
            create_native=False,
        )
        batch_op.add_column(
            sa.Column(
                "direction",
                direction_enum,
                nullable=False,
            )
        )


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table("dictation") as batch_op:
        batch_op.drop_column("direction")
