# Modelo de la tabla 'lugares': los sitios donde se celebran los eventos (teatros, plazas, museos...).
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from ..database import Base

class Lugar(Base):
    # Nombre real de la tabla en la base de datos.
    __tablename__ = "lugares"

    # Identificador único (clave primaria).
    id: Mapped[int] = mapped_column(primary_key=True)
    # Nombre del sitio (obligatorio).
    nombre: Mapped[str] = mapped_column(String(200))
    # Calle o dirección. El '| None' significa que es opcional (puede quedar vacío, o sea NULL en la BD).
    direccion:Mapped[str | None] = mapped_column(String(300))
    # Coordenadas GPS del sitio (opcionales), para poder ponerlo en un mapa.
    latitud: Mapped[float | None]
    longitud: Mapped[float | None]