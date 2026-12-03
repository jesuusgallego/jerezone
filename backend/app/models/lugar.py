from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from ..database import Base

class Lugar(Base):
    __tablename__ = "lugares"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(200))
    direccion:Mapped[str | None] = mapped_column(String(300))
    latitud: Mapped[float | None]
    longitud: Mapped[float | None]