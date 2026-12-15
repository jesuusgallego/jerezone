# Archivo de configuración de Alembic (la herramienta de migraciones).
# Una migración es un script que cambia la estructura de la base de datos (crear tablas, columnas...) y deja un historial de cambios, como un 'git' pero para la BD.
# Alembic ejecuta este archivo cada vez que lanzamos un comando (alembic upgrade head, alembic revision --autogenerate...).
from logging.config import fileConfig

from sqlalchemy import engine_from_config
from sqlalchemy import pool

from alembic import context

# Importamos nuestra configuración y la base de los modelos para que Alembic conozca la URL de la BD y las tablas.
from app.config import settings
from app.database import Base
# Este import parece que no se usa, pero hace falta: al importar los modelos se registran todas las tablas en Base.metadata,
# y sin él Alembic no las vería al autogenerar migraciones.
from app import models

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config
# Sustituimos la URL del alembic.ini por la database_url de nuestro .env, así la contraseña no se escribe en el .ini.
# El replace de % por %% es porque la configuración de Alembic usa % de forma especial y, si la contraseña llevara un %, daría error.
config.set_main_option("sqlalchemy.url", settings.database_url.replace("%", "%%"))

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# add your model's MetaData object here
# for 'autogenerate' support
# from myapp import mymodel
# target_metadata = mymodel.Base.metadata
# Con esto le decimos a Alembic cuál es el 'plano' de nuestras tablas (los modelos), para compararlo con la BD real al autogenerar migraciones.
target_metadata = Base.metadata

# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


# Modo OFFLINE: no se conecta a la BD, solo genera el SQL como texto (útil para revisarlo o ejecutarlo a mano).
def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


# Modo ONLINE (el normal): se conecta a la BD y ejecuta las migraciones directamente.
def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        # NullPool = no mantiene un conjunto de conexiones abiertas: abre una y la cierra al terminar (suficiente para una migración).
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


# Según cómo se haya lanzado el comando (con la opción --sql o sin ella) se elige un modo u otro.
if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
