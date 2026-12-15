# Aquí juntamos todos los modelos en un solo sitio, para poder hacer 'from app.models import Evento, Lugar...'.
# Además, al importar este paquete Python carga todos los modelos, y así Alembic ve todas las tablas.
from .categoria import Categoria
from .lugar import Lugar
from .usuario import Rol, Usuario
from .evento import Evento, Origen, Sesion