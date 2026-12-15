# Aquí montamos la conexión con la base de datos usando SQLAlchemy (un ORM: nos deja manejar las tablas como si fueran clases de Python).
from sqlalchemy import create_engine, MetaData
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from .config import settings

# El engine es el 'motor' que gestiona las conexiones con la base de datos.
# pool_pre_ping=True -> antes de reutilizar una conexión comprueba que sigue viva (así evitamos errores si se ha cortado).
engine = create_engine(settings.database_url, pool_pre_ping=True)

# Fábrica de sesiones. Una sesión es como una 'conversación' con la BD: ahí añadimos, consultamos y guardamos cambios.
# autoflush=False -> no manda los cambios a la BD automáticamente antes de cada consulta.
# expire_on_commit=False -> después de un commit los objetos no se 'caducan', así podemos seguir leyendo sus datos sin otra consulta.
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

# Dependencia de FastAPI: abre una sesión, se la 'presta' a la ruta que la pida (yield) y, cuando la ruta termina,
# la cierra siempre (finally), haya ido bien o mal. De momento ninguna ruta la usa, pero ya la dejamos preparada.
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Convención de nombres para índices (ix), claves únicas (uq), checks (ck), claves foráneas (fk) y claves primarias (pk).
# Así todas las restricciones tienen un nombre predecible (ej: pk_eventos) y Alembic puede modificarlas o borrarlas sin problemas.
# Los %(...)s son huecos que SQLAlchemy rellena con el nombre de la tabla/columna.
NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

# Clase base de la que heredan todos los modelos (Evento, Lugar...). Guarda el metadata (la lista de tablas),
# que es lo que usa Alembic para generar las migraciones.
class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING_CONVENTION)