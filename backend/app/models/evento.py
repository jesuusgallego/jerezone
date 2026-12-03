from datetime import datetime
from decimal import Decimal
from enum import StrEnum
from sqlalchemy import(
    CheckConstraint, DateTime, Enum, ForeignKey, Numeric, String, Text, false, func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from ..database import Base
from .categoria import Categoria
from .lugar import Lugar
from .usuario import Usuario

class Origen(StrEnum):
    AYUNTAMIENTO = "ayuntamiento"
    ORGANIZADOR = "organizador"

class Evento(Base):
    __tablename__ = "eventos"

    id: Mapped[int] = mapped_column(primary_key=True)
    titulo: Mapped[str] = mapped_column(String(300))
    subtitulo: Mapped[str | None] = mapped_column(String(300))
    descripcion: Mapped[str | None] = mapped_column(Text)
    url_imagen: Mapped[str | None] = mapped_column(String(500))
    texto_alt_imagen: Mapped[str | None] = mapped_column(String(300))
    precio: Mapped[Decimal | None] = mapped_column(Numeric(8, 2))
    origen: Mapped[Origen] = mapped_column(
        Enum(
            Origen,
            name="origen",
            native_enum=False,
            create_constraint=True,
            length=20,
            values_callable=lambda origenes: [o.value for o in origenes],
        )
    )

    id_categoria: Mapped[int] = mapped_column(ForeignKey("categorias.id"))
    id_lugar: Mapped[int] = mapped_column(ForeignKey("lugares.id"))
    id_organizador: Mapped[int | None] = mapped_column(ForeignKey("usuarios.id"))

    fecha_creacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    fecha_actualizacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    categoria: Mapped[Categoria] = relationship()
    lugar: Mapped[Lugar] = relationship()
    organizador: Mapped[Usuario | None] = relationship()
    sesiones: Mapped[list["Sesion"]] = relationship(
        back_populates="evento", cascade="all, delete-orphan"
    )

class Sesion(Base):
    __tablename__ = "sesiones"
    __table_args__ = (
        CheckConstraint("fecha_fin >= fecha_inicio", name="fin_despues_de_inicio"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    id_evento: Mapped[int] = mapped_column(
        ForeignKey("eventos.id", ondelete="CASCADE"), index=True
    )
    fecha_inicio: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    fecha_fin: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    cancelado: Mapped[bool] = mapped_column(default=False, server_default=false())
    id_externo: Mapped[str | None] = mapped_column(String(50), unique=True)
    url_origen: Mapped[str | None] = mapped_column(String(500))
    fecha_modificacion_origen: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )

    evento: Mapped[Evento] = relationship(back_populates="sesiones")