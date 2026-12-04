"""Cargar categorías

Revision ID: 2038fcc96137
Revises: 29f937396cd9
Create Date: 2026-12-04 09:50:11.629008

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '2038fcc96137'
down_revision: Union[str, Sequence[str], None] = '29f937396cd9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

CATEGORIAS = [
    "Flamenco",
    "Zambombas",
    "Música",
    "Teatro",
    "Infantil",
    "Vino y gastronomía",
    "Caballos",
    "Exposiciones",
    "Deportes",
    "Otros",
]

categorias = sa.table("categorias", sa.column("nombre", sa.String))


def upgrade() -> None:
    op.bulk_insert(categorias, [{"nombre": nombre} for nombre in CATEGORIAS])


def downgrade() -> None:
    op.execute(categorias.delete().where(categorias.c.nombre.in_(CATEGORIAS)))
