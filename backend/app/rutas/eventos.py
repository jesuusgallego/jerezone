# Rutas públicas de la agenda: se pueden consultar sin token ni cuenta
from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session, contains_eager, joinedload, selectinload
from app.database import get_db
from app.esquemas import EventoSalida, EventoDetalleSalida
from app.models import Evento, Sesion

router = APIRouter(prefix="/eventos", tags=["Eventos"])

# response_model -> FastAPI convierte lo que devolvemos al formato de EventoSalida
# desde es opcional. Si no se pone, se muestra a partir de ahora
@router.get("", response_model=list[EventoSalida])
def listar_eventos(desde: date | None = None, db: Session = Depends(get_db)):
    # A partir de cuándo nos interesan las sesiones
    limite = desde or func.now()

    consulta = (
        select(Evento)
        # Unimos cada evento con sus sesiones para filtrar y ordenar por fecha
        .join(Evento.sesiones)
        .where(
            # Fuera las canceladas y terminadas. coalesce usa la fecha fin, y si no hay, la de inicio
            Sesion.cancelado.is_(False),
            func.coalesce(Sesion.fecha_fin, Sesion.fecha_inicio) >= limite,
        )
        .options(
            # evento.sesiones se rellena SOLO con las sesiones que pasan el filtro
            contains_eager(Evento.sesiones),
            # La categoría y el lugar vienen en la misma consulta
            joinedload(Evento.categoria),
            joinedload(Evento.lugar),
        )
        # Primero lo que empieza antes
        .order_by(Sesion.fecha_inicio, Evento.id)
    )

    # El join repite el evento una vez por sesión, unique() los junta
    return db.scalars(consulta).unique().all()

# Devuelve un solo evento con todas sus sesiones
@router.get("/{id_evento}", response_model=EventoDetalleSalida)
def obtener_evento(id_evento: int, db: Session = Depends(get_db)):
    consulta = (
        select(Evento)
        .where(Evento.id == id_evento)
        .options(
            # Cada envento tiene una categoría y un lugar, van en la misma consulta
            joinedload(Evento.categoria),
            joinedload(Evento.lugar),
            # Un evento puede tener muchas sesiones, por lo que las pedimos
            # en una segunda consulta
            selectinload(Evento.sesiones),
        )
    )
    evento = db.scalars(consulta).first()

    # Si el id no existe, devuelve un error 404
    if evento is None:
        raise HTTPException(status_code=404, detail="Evento no encontrado")

    return evento