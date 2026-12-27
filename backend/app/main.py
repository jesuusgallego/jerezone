# Punto de entrada de la API (el backend). Se puede arrancar con uvicorn, por ejemplo: uvicorn app.main:app --reload (desde la carpeta backend).
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from .config import settings
from .database import engine
from .rutas.importar import router as router_importar
from .rutas.eventos import router as router_eventos
from .rutas.auth import router as router_auth

# Creamos la aplicación FastAPI. El título es el que sale en la documentación automática (/docs).
app = FastAPI(title=f"{settings.app_name} - API")

# CORS: por seguridad el navegador bloquea que una web (nuestro frontend, en el puerto 5173) llame a otra dirección (la API)
# salvo que la API lo permita. Aquí decimos qué webs tienen permiso.
app.add_middleware(
    CORSMiddleware,
    # Convertimos el texto 'url1,url2' del .env en una lista, quitando los espacios que sobren en cada una.
    allow_origins = [o.strip() for o in settings.cors_origins.split(",")],
    # Permitimos todos los métodos HTTP (GET, POST...) y todas las cabeceras.
    allow_methods = ["*"],
    allow_headers = ["*"]
)

#Enganchamos las rutas de importación y eventos a la app
app.include_router(router_importar)
app.include_router(router_eventos)
app.include_router(router_auth)

# Ruta de comprobación: sirve para ver rápido si la API está levantada. Devuelve {"status": "ok"}.
# El frontend la usa para saber si tiene conexión con el backend.
@app.get("/health")
def health():
    return {"status": "ok"}

# Igual que la anterior, pero comprobando también la base de datos: abrimos una conexión y lanzamos un SELECT 1
# (una consulta mínima que solo sirve para ver si la BD responde). Si la BD está caída, esta ruta da error.
@app.get("/health/db")
def health_db():
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return {"db": "ok"}