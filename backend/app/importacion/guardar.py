import sys
from pathlib import Path
from datetime import datetime, timezone

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.importacion.esquemas import LugarAyto, EventoAyto
from app.importacion.lector import leer_fichero
from app.importacion.transformar import (
    calcular_fin,
    clave_agrupacion,
    elegir_categoria,
    elegir_imagen,
    limpiar_html,
    normalizar,
)
from app.models import Categoria, Lugar, Evento, Origen, Sesion

def cargar_categorias(db: Session) -> dict[str, Categoria]:
    return {c.nombre: c for c in db.scalars(select(Categoria))}

def cargar_lugares(db: Session) -> dict[str, Lugar]:
    return {normalizar(l.nombre): l for l in db.scalars(select(Lugar))}

def cargar_sesiones(db: Session) -> dict[str, Sesion]:
    consulta = select(Sesion).where(Sesion.id_externo.is_not(None))
    return {s.id_externo: s for s in db.scalars(consulta)}

def cargar_eventos(db: Session) -> dict[tuple, Evento]:
    consulta = select(Evento).where(Evento.origen == Origen.AYUNTAMIENTO)
    return {
        clave_agrupacion(e.titulo, e.lugar.nombre, e.descripcion or ""): e
        for e in db.scalars(consulta)
    }

def obtener_lugar(db: Session, lugares: dict[str, Lugar], datos: LugarAyto) -> Lugar:
    clave = normalizar(datos.nombre)
    if clave not in lugares:
        lugares[clave] = Lugar(
            nombre=datos.nombre,
            direccion=datos.direccion,
            latitud=datos.latitud,
            longitud=datos.longitud,
        )
        db.add(lugares[clave])
    return lugares[clave]

def rellenar_evento(evento: Evento, datos: EventoAyto, categoria: Categoria, lugar: Lugar) -> None:
    imagen = elegir_imagen(datos)
    evento.titulo = datos.titulo
    evento.subtitulo = datos.subtitulo
    evento.descripcion = limpiar_html(datos.cuerpo_html)
    evento.url_imagen = imagen.url if imagen else None
    evento.texto_alt_imagen = imagen.texto_alt if imagen else None
    evento.categoria = categoria
    evento.lugar = lugar

def rellenar_sesion(sesion: Sesion, datos: EventoAyto) -> None:
    sesion.id_externo = str(datos.id_externo)
    sesion.fecha_inicio = datos.desde
    sesion.fecha_fin = calcular_fin(datos)
    sesion.url_origen = datos.url
    sesion.fecha_modificacion_origen = datos.modificado
    sesion.cancelado = False

def cancelar_desaparecidas(sesiones: dict[str, Sesion], eventos_ayto: list[EventoAyto]) -> None:
    recibidas = {str(datos.id_externo) for datos in eventos_ayto}
    ahora = datetime.now(timezone.utc)

    for id_externo, sesion in sesiones.items():
        if id_externo not in recibidas and sesion.fecha_inicio > ahora:
            sesion.cancelado = True


def guardar_eventos(db: Session, eventos_ayto: list[EventoAyto]) -> None:
    if not eventos_ayto:
        raise ValueError("El JSON no trae eventos: no se importa nada")
    
    categorias = cargar_categorias(db)
    lugares = cargar_lugares(db)
    sesiones = cargar_sesiones(db)
    eventos = cargar_eventos(db)

    for datos in eventos_ayto:
        categoria = categorias[elegir_categoria(datos)]
        lugar = obtener_lugar(db, lugares, datos.lugar)
        id_externo = str(datos.id_externo)
        sesion = sesiones.get(id_externo)

        if sesion:
            evento = sesion.evento
        else:
            descripcion = limpiar_html(datos.cuerpo_html)
            clave = clave_agrupacion(datos.titulo, lugar.nombre, descripcion)
            evento = eventos.get(clave)
            if not evento:
                evento = Evento(origen=Origen.AYUNTAMIENTO)
                eventos[clave] = evento
                db.add(evento)
            sesion = Sesion()
            sesiones[id_externo] = sesion
            evento.sesiones.append(sesion)

        rellenar_evento(evento, datos, categoria, lugar)
        rellenar_sesion(sesion, datos)

    cancelar_desaparecidas(sesiones, eventos_ayto)

if __name__ == "__main__":
    with SessionLocal() as db:
        guardar_eventos(db, leer_fichero(Path(sys.argv[1])))
        db.commit()
        print("Eventos:", db.scalar(select(func.count(Evento.id))))
        print("Sesiones:", db.scalar(select(func.count(Sesion.id))))
        