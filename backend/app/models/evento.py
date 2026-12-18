# Modelos de 'eventos' y de 'sesiones'.
# Idea importante: un Evento es la actividad en sí (por ejemplo, una obra de teatro) y una Sesión es cada fecha/hora concreta en la que se hace.
# Así, un evento con 5 funciones es 1 evento con 5 sesiones, en vez de 5 eventos repetidos.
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

# De dónde viene el evento: del Ayuntamiento (se importa de su JSON) o de un organizador (lo publica un usuario).
class Origen(StrEnum):
    AYUNTAMIENTO = "ayuntamiento"
    ORGANIZADOR = "organizador"

class Evento(Base):
    # Nombre real de la tabla en la base de datos.
    __tablename__ = "eventos"

    # Identificador único del evento (clave primaria).
    id: Mapped[int] = mapped_column(primary_key=True)
    # Título del evento (obligatorio).
    titulo: Mapped[str] = mapped_column(String(300))
    # Los campos con '| None' son opcionales: pueden quedar vacíos (NULL en la BD).
    subtitulo: Mapped[str | None] = mapped_column(String(300))
    # Text = texto largo sin límite de caracteres. El importador guarda aquí la descripción en HTML, ya limpiada.
    descripcion: Mapped[str | None] = mapped_column(Text)
    # Imagen del evento: su URL y su texto alternativo (alt), que sirve para accesibilidad.
    url_imagen: Mapped[str | None] = mapped_column(String(500))
    texto_alt_imagen: Mapped[str | None] = mapped_column(String(300))
    # Numeric(8, 2) = hasta 8 dígitos en total, 2 de ellos decimales. Usamos Decimal y no float para no tener errores de redondeo con el dinero.
    precio: Mapped[Decimal | None] = mapped_column(Numeric(8, 2))
    # Origen del evento (Ayuntamiento u organizador). Mismo truco que con el rol del usuario: se guarda como texto con un CHECK.
    origen: Mapped[Origen] = mapped_column(
        Enum(
            Origen,
            name="origen",
            # Texto normal + CHECK, no el ENUM nativo de Postgres (igual que en Usuario.rol).
            native_enum=False,
            create_constraint=True,
            length=20,
            # Se guarda el valor ('ayuntamiento') y no el nombre de la constante ('AYUNTAMIENTO').
            values_callable=lambda origenes: [o.value for o in origenes],
        )
    )

    # Claves foráneas (ForeignKey): guardan el id de una fila de OTRA tabla.
    # Cada evento tiene obligatoriamente una categoría y un lugar.
    id_categoria: Mapped[int] = mapped_column(ForeignKey("categorias.id"))
    id_lugar: Mapped[int] = mapped_column(ForeignKey("lugares.id"))
    # El organizador es opcional: los eventos del Ayuntamiento no tienen (NULL) y los publicados por un usuario sí.
    id_organizador: Mapped[int | None] = mapped_column(ForeignKey("usuarios.id"))

    # Cuándo se creó el evento. La rellena la propia BD con la hora actual (server_default).
    fecha_creacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    # Última vez que se modificó. onupdate=func.now() hace que se actualice sola cada vez que se edita la fila.
    fecha_actualizacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relaciones (relationship): nos dejan acceder al objeto completo en vez de solo al id.
    # Por ejemplo, evento.lugar.nombre en lugar de buscar a mano el lugar con id_lugar.
    categoria: Mapped[Categoria] = relationship()
    lugar: Mapped[Lugar] = relationship()
    organizador: Mapped[Usuario | None] = relationship()
    # Un evento tiene MUCHAS sesiones (por eso es una lista). back_populates enlaza esta relación con 'evento' de la clase Sesion (van en pareja).
    # cascade='all, delete-orphan' -> si borramos el evento se borran sus sesiones, y si quitamos una sesión de la lista también se borra de la BD.
    sesiones: Mapped[list["Sesion"]] = relationship(
        back_populates="evento", 
        cascade="all, delete-orphan",
        # Siempre ordenadas por fecha
        order_by="Sesion.fecha_inicio"
    )

# Cada fecha/hora concreta en la que ocurre un evento.
class Sesion(Base):
    __tablename__ = "sesiones"
    # Restricción CHECK a nivel de tabla: la fecha de fin no puede ser anterior a la de inicio.
    __table_args__ = (
        CheckConstraint("fecha_fin >= fecha_inicio", name="fin_despues_de_inicio"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    id_evento: Mapped[int] = mapped_column(
        # A qué evento pertenece la sesión.
        # ondelete='CASCADE' -> si se borra el evento, la propia BD borra sus sesiones.
        # index=True -> crea un índice para buscar más rápido las sesiones de un evento.
        ForeignKey("eventos.id", ondelete="CASCADE"), index=True
    )
    # Cuándo empieza (con zona horaria). Lleva índice porque se va a filtrar y ordenar mucho por fecha.
    fecha_inicio: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    # Cuándo termina. Es opcional porque hay eventos sin hora de fin.
    fecha_fin: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # Si la sesión está cancelada. default=False lo pone Python y server_default=false() lo pone la propia BD.
    cancelado: Mapped[bool] = mapped_column(default=False, server_default=false())
    # Id que tiene esta sesión en el JSON del Ayuntamiento. Es único y nos sirve para saber si una sesión ya la teníamos al reimportar
    # (así la actualizamos en vez de duplicarla). Queda vacío si la sesión no viene del Ayuntamiento.
    id_externo: Mapped[str | None] = mapped_column(String(50), unique=True)
    # Enlace a la página original del evento.
    url_origen: Mapped[str | None] = mapped_column(String(500))
    # Fecha en la que se modificó por última vez este evento en el Ayuntamiento (el campo LastMod de su JSON).
    fecha_modificacion_origen: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )

    # Lado contrario de Evento.sesiones: desde una sesión podemos llegar a su evento con sesion.evento.
    evento: Mapped[Evento] = relationship(back_populates="sesiones")