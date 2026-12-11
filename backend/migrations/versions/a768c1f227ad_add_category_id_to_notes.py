from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = 'a768c1f227ad'
down_revision: Union[str, Sequence[str], None] = 'd88bed9afc30'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    tables = inspector.get_table_names()

    # Create categories if it does not already exist.
    if 'categories' not in tables:
        op.create_table(
            'categories',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('name', sa.String(length=50), nullable=False),
            sa.PrimaryKeyConstraint('id'),
            sa.UniqueConstraint('name')
        )
        op.create_index(
            'ix_categories_id', 'categories', ['id'], unique=False
        )
    else:
        columns = {
            column['name']
            for column in inspector.get_columns('categories')
        }
        required = {'id', 'name'}
        if not required.issubset(columns):
            raise RuntimeError(
                'Existing categories table has an unexpected schema.'
            )

        indexes = {
            index['name']
            for index in inspector.get_indexes('categories')
        }
        if 'ix_categories_id' not in indexes:
            op.create_index(
                'ix_categories_id', 'categories', ['id'], unique=False
            )

    with op.batch_alter_table('Notes') as batch_op:
        batch_op.add_column(
            sa.Column('category_id', sa.Integer(), nullable=True)
        )
        batch_op.create_foreign_key(
            'fk_notes_category_id',
            'categories',
            ['category_id'],
            ['id']
        )


def downgrade() -> None:
    with op.batch_alter_table('Notes') as batch_op:
        batch_op.drop_constraint(
            'fk_notes_category_id',
            type_='foreignkey'
        )
        batch_op.drop_column('category_id')

    # Intentionally keep categories: it may contain pre-existing user data.
