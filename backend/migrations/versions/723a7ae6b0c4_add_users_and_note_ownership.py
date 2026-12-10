"""add users and note ownership

Revision ID: 723a7ae6b0c4
Revises: a768c1f227ad
Create Date: 2026-12-06 18:36:23.977543

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '723a7ae6b0c4'
down_revision: Union[str, Sequence[str], None] = 'a768c1f227ad'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None



def upgrade() -> None:

    # The users table and its index already exist
    # from the previous partially completed attempt.

    # Only add the missing ownership column and relationship.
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
            'ix_Notes_user_id',
            ['user_id'],
            unique=False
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

    with op.batch_alter_table('users') as batch_op:
        batch_op.drop_index('ix_users_user_id')

    op.drop_table('users')
