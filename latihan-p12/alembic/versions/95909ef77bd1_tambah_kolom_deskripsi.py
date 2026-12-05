"""tambah kolom deskripsi

Revision ID: 95909ef77bd1
Revises: 68134e0f0a30
Create Date: 2026-12-05 23:54:21.405398

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '95909ef77bd1'
down_revision: Union[str, Sequence[str], None] = '68134e0f0a30'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('matkul', sa.Column('deskripsi', sa.String(length=255), nullable=True))


def downgrade() -> None:
    op.drop_column('matkul', 'deskripsi')