"""Create Unique constraint of 'word_id', 'translation_id' and 'vocabulary_id' for VocabularyEntry model

Revision ID: d1dacb756de8
Revises:
Create Date: 2026-07-07 18:00:30.005810

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "d1dacb756de8"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table("vocabulary_entries") as batch_op:
        batch_op.create_unique_constraint(
            constraint_name="unique_vocabulary_entry",
            columns=["word_id", "translation_id", "vocabulary_id"],
        )


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table("vocabulary_entries") as batch_op:
        batch_op.drop_constraint(
            constraint_name="unique_vocabulary_entry", type_="unique"
        )
