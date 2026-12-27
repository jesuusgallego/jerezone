# Modelo de la tabla 'usuarios': la gente que se registra en la app (usuarios normales, organizadores de eventos y administradores).
from datetime import datetime
from enum import StrEnum

from sqlalchemy import DateTime, Enum, String, func
from sqlalchemy.orm import Mapped, mapped_column

from ..database import Base

# Los roles posibles. StrEnum es una enumeración cuyos valores son textos, así que se guardan como texto en la BD.
# USUARIO = usuario normal | ORGANIZADOR = el que publica sus propios eventos | ADMIN = administra la app.
class Rol(StrEnum):
    USUARIO = "usuario"
    ORGANIZADOR = "organizador"
    ADMIN = "admin"

class Usuario(Base):
    # Nombre real de la tabla en la base de datos.
    __tablename__ = "usuarios"

    # Identificador único (clave primaria).
    id: Mapped[int] = mapped_column(primary_key=True)
    # Correo del usuario: máximo 254 caracteres (el límite habitual de un email) y único, no puede haber dos cuentas con el mismo.
    email: Mapped[str] = mapped_column(String(254), unique=True)
    # NO guardamos la contraseña tal cual, sino su hash (una versión cifrada que no se puede deshacer).
    # Así, si se filtrase la base de datos, no se verían las contraseñas reales.
    hash_contrasena: Mapped[str] = mapped_column(String(255))
    # Nombre del usuario o nombre del local si se trata de un organizador.
    nombre: Mapped[str] = mapped_column(String(100))
    # Tipo de local. Solo es rellenado por los organizadores, en los
    # demás usuarios queda vacío
    tipo_organizador: Mapped[str | None] = mapped_column(String(50))
    # Rol del usuario. Lo guardamos como texto con un CHECK que solo deja meter valores válidos (ver las opciones de Enum de abajo).
    rol: Mapped[Rol] = mapped_column(
        Enum(
            Rol,
            # Nombre que tendrá el tipo/restricción en la BD.
            name="rol",
            # native_enum=False -> se guarda como un VARCHAR normal, no como un tipo ENUM propio de Postgres (es más fácil de migrar después).
            # create_constraint=True -> crea un CHECK para que solo se puedan guardar los valores del enum.
            # length=20 -> longitud máxima del texto.
            native_enum=False,
            create_constraint=True,
            length=20,
            # Guarda en la BD el valor del enum ('usuario') y no el nombre de la constante ('USUARIO').
            values_callable=lambda roles: [r.value for r in roles],
        ),
        # default = valor que pone SQLAlchemy desde Python si no indicamos rol; server_default = lo mismo pero a nivel de la propia BD.
        # Por defecto, todo el mundo que se registra es un usuario normal.
        default=Rol.USUARIO,
        server_default=Rol.USUARIO.value,
    )
    # Fecha y hora (con zona horaria) en la que se creó el usuario. server_default=func.now() hace que la rellene la propia BD con la hora actual.
    fecha_creacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )