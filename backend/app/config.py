# Este archivo lee la configuración de la app (la URL de la base de datos, etc.) desde el fichero .env,
# así no dejamos contraseñas ni datos sensibles escritos directamente en el código.
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

# Ruta al .env. Partimos de este archivo (config.py) y vamos subiendo carpetas:
# parents[0] = app, parents[1] = backend, parents[2] = raíz del proyecto (que es donde está el .env).
ENV_FILE = Path(__file__).resolve().parents[2] / ".env"

# Clase con todos los ajustes de la app. Al heredar de BaseSettings, pydantic rellena cada campo buscando
# una variable con el mismo nombre (en el .env o en las variables de entorno) y comprueba que el tipo sea correcto.
class Settings(BaseSettings):
    # env_file = de dónde leer las variables.
    # extra = 'ignore' -> si el .env tiene variables que no declaramos aquí (por ejemplo las de Postgres para docker), no da error, las ignora.
    model_config = SettingsConfigDict(env_file = ENV_FILE, extra = "ignore")

    # URL de conexión a la base de datos. Es obligatoria (no tiene valor por defecto): si falta, la app no arranca.
    database_url: str
    # Nombre de la app. Se usa para el título de la API (se ve en la documentación automática).
    app_name: str = "JereZone"

    # Webs que tienen permiso para llamar a la API desde el navegador (CORS), separadas por comas.
    # Por defecto es el servidor de desarrollo del frontend (Vite, puerto 5173).
    cors_origins: str = "http://localhost:5173"

    # Clave secreta que hay que mandar para poder lanzar la importación. Así no la puede ejecutar cualquiera que conozca la URL.
    # No tiene valor por defecto: si falta en el .env, la app no arranca
    token_importacion: str

    # Dirección de la API de eventos del Ayuntamiento. Es opcional porque todavía no tenemos la real.
    url_ayuntamiento: str | None = None

    # Clave secreta con la que se firman los tokens de sesión
    # Es obligatoria, si no se encuentra en el .env, la app no empieza a funcionar
    clave_jwt: str

# Creamos UNA sola instancia de la configuración y la importamos desde el resto de archivos (from .config import settings).
settings = Settings()