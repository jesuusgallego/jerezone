# Tercer paso del importador: coge los eventos ya leídos y transformados y los GUARDA en la base de datos.
# Se puede ejecutar varias veces con el mismo JSON sin duplicar nada: si una sesión ya existe se actualiza y si no, se crea (por eso usamos el id_externo).
# Flujo: cargamos lo que ya hay en la BD en diccionarios -> recorremos los eventos del JSON -> creamos o actualizamos -> cancelamos lo que haya desaparecido.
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

# Las funciones cargar_* leen de la BD lo que ya existe y lo meten en diccionarios, para poder buscar rápido sin hacer una consulta por cada evento.
# Esta devuelve {nombre de categoría: objeto Categoria}.
def cargar_categorias(db: Session) -> dict[str, Categoria]:
    return {c.nombre: c for c in db.scalars(select(Categoria))}

# Devuelve {nombre normalizado: Lugar}. Normalizamos el nombre para que 'Plaza Arenal' y 'plaza arenal ' cuenten como el mismo lugar.
def cargar_lugares(db: Session) -> dict[str, Lugar]:
    return {normalizar(l.nombre): l for l in db.scalars(select(Lugar))}

# Devuelve {id_externo: Sesion}, solo con las sesiones que vienen del Ayuntamiento (las que tienen id_externo).
def cargar_sesiones(db: Session) -> dict[str, Sesion]:
    consulta = select(Sesion).where(Sesion.id_externo.is_not(None))
    return {s.id_externo: s for s in db.scalars(consulta)}

# Devuelve {clave de agrupación: Evento}, solo con los eventos del Ayuntamiento.
# Usamos la misma clave que en transformar.py para reconocer si un evento ya estaba guardado.
def cargar_eventos(db: Session) -> dict[tuple, Evento]:
    consulta = select(Evento).where(Evento.origen == Origen.AYUNTAMIENTO)
    return {
        clave_agrupacion(e.titulo, e.lugar.nombre, e.descripcion or ""): e
        for e in db.scalars(consulta)
    }

# Devuelve el Lugar de un evento: si ya existe (comparando por nombre normalizado) lo reutiliza,
# y si no, crea uno nuevo y lo añade a la sesión de la BD. Así no se duplican los lugares.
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

# Copia los datos del JSON al objeto Evento (título, descripción ya limpia, imagen, categoría y lugar).
# Sirve tanto para eventos nuevos como para actualizar los que ya existían.
def rellenar_evento(evento: Evento, datos: EventoAyto, categoria: Categoria, lugar: Lugar) -> None:
    imagen = elegir_imagen(datos)
    evento.titulo = datos.titulo
    evento.subtitulo = datos.subtitulo
    evento.descripcion = limpiar_html(datos.cuerpo_html)
    # Si no hay ninguna imagen válida, guardamos None (vacío).
    evento.url_imagen = imagen.url if imagen else None
    evento.texto_alt_imagen = imagen.texto_alt if imagen else None
    evento.categoria = categoria
    evento.lugar = lugar

# Copia los datos de fecha del JSON a la Sesión.
# Fíjate en que siempre la deja con cancelado=False: si antes se había cancelado y vuelve a aparecer en el JSON, se 'descancela'.
def rellenar_sesion(sesion: Sesion, datos: EventoAyto) -> None:
    sesion.id_externo = str(datos.id_externo)
    sesion.fecha_inicio = datos.desde
    sesion.fecha_fin = calcular_fin(datos)
    sesion.url_origen = datos.url
    sesion.fecha_modificacion_origen = datos.modificado
    sesion.cancelado = False

# Marca como canceladas las sesiones que ya teníamos en la BD pero que NO vienen en el JSON nuevo (se entiende que el Ayuntamiento las ha quitado).
# Solo toca las que aún no han empezado (fecha_inicio > ahora); las que ya pasaron no tiene sentido cancelarlas.
def cancelar_desaparecidas(sesiones: dict[str, Sesion], eventos_ayto: list[EventoAyto]) -> None:
    # Conjunto con los ids de todo lo que viene en el JSON de hoy.
    recibidas = {str(datos.id_externo) for datos in eventos_ayto}
    # Hora actual en UTC (con zona horaria, para poder compararla con las fechas de la BD).
    ahora = datetime.now(timezone.utc)

    for id_externo, sesion in sesiones.items():
        if id_externo not in recibidas and sesion.fecha_inicio > ahora:
            sesion.cancelado = True


# Función principal: recibe la sesión de BD y la lista de eventos del JSON, y deja la BD actualizada.
# OJO: aquí NO se hace commit; de eso se encarga quien la llame (mira el bloque del final).
def guardar_eventos(db: Session, eventos_ayto: list[EventoAyto]) -> None:
    # Medida de seguridad: si el JSON viene vacío, paramos. Si no, 'cancelar_desaparecidas' marcaría como canceladas TODAS las sesiones futuras.
    if not eventos_ayto:
        raise ValueError("El JSON no trae eventos: no se importa nada")
    
    # Cargamos de la BD todo lo que ya existe (una sola vez, al principio) para no consultar la BD en cada vuelta del bucle.
    categorias = cargar_categorias(db)
    lugares = cargar_lugares(db)
    sesiones = cargar_sesiones(db)
    eventos = cargar_eventos(db)

    # Recorremos cada registro del JSON del Ayuntamiento.
    for datos in eventos_ayto:
        # Buscamos la categoría nuestra que le toca. Si faltara en la BD daría KeyError; por eso hay una migración que las carga todas antes.
        categoria = categorias[elegir_categoria(datos)]
        # Reutilizamos el lugar si ya existe o creamos uno nuevo.
        lugar = obtener_lugar(db, lugares, datos.lugar)
        id_externo = str(datos.id_externo)
        # ¿Esta sesión ya la teníamos guardada? (.get devuelve None si no está).
        sesion = sesiones.get(id_externo)

        # CASO 1: la sesión ya existía -> usamos el evento al que pertenece y más abajo lo actualizamos.
        if sesion:
            evento = sesion.evento
        # CASO 2: sesión nueva. Hay que ver si pertenece a un evento que ya tenemos (otra fecha del mismo evento) o si es un evento nuevo.
        else:
            # Limpiamos la descripción para calcular la clave igual que cuando se guardó el evento.
            descripcion = limpiar_html(datos.cuerpo_html)
            # Calculamos la clave (título + lugar + descripción) para ver si es el mismo evento que otro que ya tenemos.
            clave = clave_agrupacion(datos.titulo, lugar.nombre, descripcion)
            evento = eventos.get(clave)
            # No hay ningún evento con esa clave -> creamos uno nuevo, de origen Ayuntamiento.
            if not evento:
                evento = Evento(origen=Origen.AYUNTAMIENTO)
                # Lo apuntamos en el diccionario: si dentro de este mismo JSON sale otra fecha del mismo evento, lo reutilizaremos.
                eventos[clave] = evento
                db.add(evento)
            # Creamos la sesión nueva, la apuntamos en el diccionario y la colgamos del evento (al añadirla al evento, SQLAlchemy ya se encarga de guardarla).
            sesion = Sesion()
            sesiones[id_externo] = sesion
            evento.sesiones.append(sesion)

        # Sea nuevo o ya existente, actualizamos los datos del evento y de la sesión con lo último que viene en el JSON.
        rellenar_evento(evento, datos, categoria, lugar)
        rellenar_sesion(sesion, datos)

    # Al final, cancelamos las sesiones futuras que ya no aparecen en el JSON.
    cancelar_desaparecidas(sesiones, eventos_ayto)

# Bloque para ejecutarlo desde la terminal (por ejemplo: python -m app.importacion.guardar fichero.json, desde backend).
# Abre una sesión de BD, guarda los eventos y hace el commit (aquí es donde los cambios se guardan de verdad).
# El 'with' cierra la sesión solo al terminar. Por último enseña cuántos eventos y sesiones hay en total.
if __name__ == "__main__":
    with SessionLocal() as db:
        guardar_eventos(db, leer_fichero(Path(sys.argv[1])))
        db.commit()
        print("Eventos:", db.scalar(select(func.count(Evento.id))))
        print("Sesiones:", db.scalar(select(func.count(Sesion.id))))
        