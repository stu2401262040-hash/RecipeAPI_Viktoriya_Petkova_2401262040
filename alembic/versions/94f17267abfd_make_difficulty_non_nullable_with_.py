"""make difficulty non-nullable with default easy

Revision ID: 94f17267abfd
Revises: adb7c12575c0
Create Date: 2026-11-26 14:08:19.903262

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '94f17267abfd'
down_revision: Union[str, None] = 'adb7c12575c0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("UPDATE recipes SET difficulty = 'easy' WHERE difficulty IS NULL")
    with op.batch_alter_table('recipes', schema=None) as batch_op:
        batch_op.alter_column('difficulty',
               existing_type=sa.VARCHAR(length=6),
               nullable=False,
               server_default='easy')


def downgrade() -> None:
    with op.batch_alter_table('recipes', schema=None) as batch_op:
        batch_op.alter_column('difficulty',
               existing_type=sa.VARCHAR(length=6),
               nullable=True,
               server_default=None)
