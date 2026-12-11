from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = 'd88bed9afc30'
down_revision: Union[str, Sequence[str], None] = 'cd19147f2be2'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Existing NULL values must be fixed before enforcing NOT NULL.
    op.execute(
        sa.text('UPDATE "Notes" SET is_complete = 0 WHERE is_complete IS NULL')
    )

    with op.batch_alter_table('Notes') as batch_op:
        batch_op.alter_column(
            'is_complete',
            existing_type=sa.Boolean(),
            nullable=False
        )


def downgrade() -> None:
    with op.batch_alter_table('Notes') as batch_op:
        batch_op.alter_column(
            'is_complete',
            existing_type=sa.Boolean(),
            nullable=True
        )
