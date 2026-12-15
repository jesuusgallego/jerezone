"""Cargar categorías

Revision ID: 2038fcc96137
Revises: 29f937396cd9
Create Date: 2026-12-04 09:50:11.629008

"""
# Segunda migración: no cambia la estructura de la BD, solo METE DATOS.
# Carga las categorías fijas en la tabla 'categorias' para que el importador las encuentre ya creadas.
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '2038fcc96137'
# down_revision = esta migración va justo después de la 29f937396cd9 (la del esquema inicial).
down_revision: Union[str, Sequence[str], None] = '29f937396cd9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# Categorías que se crean al aplicar la migración.
# Las categorías del Ayuntamiento se traducen a estas (mira PRIORIDAD_CATEGORIAS en transformar.py).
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

# Descripción mínima de la tabla (solo la columna que necesitamos) para poder insertar y borrar filas.
# No usamos el modelo real porque una migración tiene que seguir funcionando aunque el modelo cambie en el futuro.
categorias = sa.table("categorias", sa.column("nombre", sa.String))


# Inserta todas las categorías de golpe (bulk_insert).
def upgrade() -> None:
    op.bulk_insert(categorias, [{"nombre": nombre} for nombre in CATEGORIAS])


# Deshace la migración: borra solo las categorías que insertamos nosotros (las de la lista CATEGORIAS).
def downgrade() -> None:
    op.execute(categorias.delete().where(categorias.c.nombre.in_(CATEGORIAS)))
