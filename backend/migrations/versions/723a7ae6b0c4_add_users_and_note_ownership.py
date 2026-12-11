from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = '723a7ae6b0c4'
down_revision: Union[str, Sequence[str], None] = 'a768c1f227ad'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    tables = inspector.get_table_names()

    # Create users if it does not already exist.
    if 'users' not in tables:
        op.create_table(
            'users',
            sa.Column('user_id', sa.Integer(), nullable=False),
            sa.Column('username', sa.String(length=50), nullable=False),
            sa.Column('email', sa.String(length=50), nullable=False),
            sa.Column('password_hash', sa.String(length=255), nullable=False),
            sa.Column(
                'created_at',
                sa.DateTime(timezone=True),
                server_default=sa.text('(CURRENT_TIMESTAMP)'),
                nullable=False
            ),
            sa.PrimaryKeyConstraint('user_id'),
            sa.UniqueConstraint('username'),
            sa.UniqueConstraint('email')
        )
        op.create_index(
            'ix_users_user_id', 'users', ['user_id'], unique=False
        )
    else:
        columns = {
            column['name']
            for column in inspector.get_columns('users')
        }
        required = {
            'user_id', 'username', 'email', 'password_hash', 'created_at'
        }
        if not required.issubset(columns):
            raise RuntimeError(
                'Existing users table has an unexpected schema.'
            )

        indexes = {
            index['name']
            for index in inspector.get_indexes('users')
        }
        if 'ix_users_user_id' not in indexes:
            op.create_index(
                'ix_users_user_id', 'users', ['user_id'], unique=False
            )

    with op.batch_alter_table(
        'Notes',
        naming_convention={
            "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s"
        }
    ) as batch_op:
        batch_op.add_column(
            sa.Column('user_id', sa.Integer(), nullable=True)
        )
        batch_op.create_index(
            'ix_Notes_user_id', ['user_id'], unique=False
        )
        batch_op.create_foreign_key(
            'fk_notes_user_id_users',
            'users',
            ['user_id'],
            ['user_id']
        )


def downgrade() -> None:
    with op.batch_alter_table(
        'Notes',
        naming_convention={
            "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s"
        }
    ) as batch_op:
        batch_op.drop_constraint(
            'fk_notes_user_id_users',
            type_='foreignkey'
        )
        batch_op.drop_index('ix_Notes_user_id')
        batch_op.drop_column('user_id')

    # Intentionally keep users: it may contain pre-existing user data.
