# Esquemas de SALIDA: definen qué datos de cada evento devuelve la API
# (los de importacion/esquemas.py son los de ENTRADA, lo que manda el Ayuntamiento)
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict
from app.models import Origen

# Clase base para no repetir la configuración en todos los esquemas
# from_attributes=True deja que Pydantic lea directamiente los objetos de SQLAlchemy
class EsquemaSalida(BaseModel):
    model_config= ConfigDict(from_attributes=True)

# La categoría del evento
class CategoriaSalida(EsquemaSalida):
    id: int
    nombre: str

# Dónde se celebra
class LugarSalida(EsquemaSalida):
    nombre: str
    direccion: str | None

# Cada fecha y hora concreta de cada sesión del evento
class SesionSalida(EsquemaSalida):
    id: int
    fecha_inicio: datetime
    fecha_fin: datetime | None

# Un evento tal cual como se verá en el frontend
class EventoSalida(EsquemaSalida):
    id: int
    titulo: str
    subtitulo: str | None
    url_imagen: str | None
    texto_alt_imagen: str | None
    precio: Decimal | None
    # Con esto se decide si se pone la etiquete "Oficial" o no
    origen: Origen
    categoria: CategoriaSalida
    lugar: LugarSalida
    sesiones: list[SesionSalida]

# En el detalle la sesión lleva además si está cancelada y el enlace original
class SesionDetalleSalida(SesionSalida):
    cancelado: bool
    url_origen: str | None

# Un evento con todos sus datos, para la página de detalle
# Hereda todo de EventoSalida y solo añadimos lo que cambia
class EventoDetalleSalida(EventoSalida):
    # HTML que ya se limpió con nh3 al importar
    descripcion: str | None
    # Sustituimos la lista de sesiones por la versión con más campos
    sesiones: list[SesionDetalleSalida]