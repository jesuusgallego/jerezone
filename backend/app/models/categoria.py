# Modelo de la tabla 'categorias': los tipos de evento (Teatro, Música, Exposiciones...). Cada fila es una categoría.
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from ..database import Base

class Categoria(Base):
    # Nombre real de la tabla en la base de datos.
    __tablename__ = "categorias"

    # Identificador único de la fila (clave primaria). Se va autoincrementando solo.
    id: Mapped[int] = mapped_column(primary_key=True)
    # Nombre de la categoría: máximo 50 caracteres y no se puede repetir (unique=True).
    nombre: Mapped[str] = mapped_column(String(50), unique=True)