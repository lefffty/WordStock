"""Create check constraint on n_correct field of dictation model

Revision ID: ff0796aaf963
Revises: d1dacb756de8
Create Date: 2026-07-07 20:02:41.765937

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "ff0796aaf963"
down_revision: Union[str, Sequence[str], None] = "d1dacb756de8"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table("dictation") as batch_op:
        batch_op.create_check_constraint(
            condition="n_correct >= 0",
            constraint_name="chech_n_correct_field_value_is_gte_zero",
        )


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table("dictation") as batch_op:
        batch_op.drop_constraint(
            constraint_name="chech_n_correct_field_value_is_gte_zero",
            type_="check",
        )
