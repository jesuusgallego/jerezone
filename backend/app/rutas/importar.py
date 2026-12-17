# Ruta para lanzar la importación de eventos del Ayuntamiento: POST /importar/ayuntamiento
# Junta los pasos que ya teníamos: descargar el JSON -> validarlo -> guardarlo en la BD
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import ValidationError
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.importacion.descargar import ErrorDescarga, descargar_json
from app.importacion.guardar import guardar_eventos
from app.importacion.lector import leer_json
from app.models import Evento, Sesion
from app.seguridad import verificar_token

# Un router es un grupo de rutas que luego enganchamos a la app main.py
# prefix -> todas las rutas del grupo empiezan por /importar
# tags -> para que salgan agrupadas en la documentación
# dependencies -> el token se comprueba en TODAS las rutas del grupo, así no se nos queda ninguna sin proteger
router = APIRouter(
    prefix = "/importar",
    tags=["Importación"],
    dependencies=[Depends(verificar_token)],
)

# Con Depends(get_db) FastAPI nos presta una sesión de la BD y la cierra él solo al terminar
@router.post("/ayuntamiento")
def importar_ayuntamiento(db: Session = Depends(get_db)):
    # Descargamos el JSON
    try:
        contenido = descargar_json()
    except ErrorDescarga as error:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(error)) from error

    # Comprobamos que tiene el formato que esperamos
    try:
        eventos = leer_json(contenido)
    except ValidationError as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"El JSON del Ayuntamiento no tiene el formato esperado ({error.error_count()} errores)",
        ) from error

    # Lo guardamos. Salta ValueError si el JSON viene vacío, para no cancelar todas las sesiones sin querer
    try:
        guardar_eventos(db, eventos)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(error)) from error

    # guardar_eventos no hace commit, así que se hace aquí, si nada ha fallado
    db.commit()

    # Devolvemos un resumen por pantalla para comprobar que todo ha funcionado
    return {
        "elementos_recibidos": len(eventos),
        "eventos_totales": db.scalar(select(func.count(Evento.id))),
        "sesiones_totales": db.scalar(select(func.count(Sesion.id))),
    }