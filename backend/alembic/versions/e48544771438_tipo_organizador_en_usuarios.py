"""tipo_organizador en usuarios

Revision ID: e48544771438
Revises: 2038fcc96137
Create Date: 2026-12-27 12:17:27.251498

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e48544771438'
down_revision: Union[str, Sequence[str], None] = '2038fcc96137'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Añade la columna; admite vacíos para no romper las cuentas que ya existan
    op.add_column('usuarios', sa.Column('tipo_organizador', sa.String(length=50), nullable=True))
    # ### end Alembic commands ###


def downgrade() -> None:
    """Downgrade schema."""
    # Deshace el cambio, quita la columna
    op.drop_column('usuarios', 'tipo_organizador')
    # ### end Alembic commands ###
