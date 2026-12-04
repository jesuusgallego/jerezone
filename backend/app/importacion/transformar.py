import sys
from collections import Counter
from pathlib import Path
from datetime import datetime, timedelta
import nh3
import re
import unicodedata
from html import unescape
from app.importacion.esquemas import EventoAyto, ImagenAyto
from app.importacion.lector import leer_fichero

PRIORIDAD_CATEGORIAS = [
    ("Teatro", "Teatro"),
    ("Títeres", "Teatro"),
    ("Concierto", "Música"),
    ("Exposiciones", "Exposiciones"),
    ("Vino - enología", "Vino y gastronomía"),
    ("Gastronomía", "Vino y gastronomía"),
    ("Infantil", "Infantil"),
    ("Deportes", "Deportes"),
    ("Motor", "Deportes"),
]

EXTENSIONES_IMAGEN = (".jpg", ".jpeg", ".png")

ETIQUETAS_PERMITIDAS = {
    "p", "br", "hr", "strong", "b", "em", "i", "u",
    "ul", "ol", "li", "a", "h2", "h3", "h4", "h5", "blockquote",
}

ATRIBUTOS_PERMITIDOS = {"a": {"href", "title"}
}

ESQUEMAS_URL = {"http", "https", "mailto", "tel"}

def elegir_categoria(evento: EventoAyto) -> str:
    nombres = {categoria.nombre for categoria in evento.categorias}
    for nombre_ayto, nombre_propio in PRIORIDAD_CATEGORIAS:
        if nombre_ayto in nombres:
            return nombre_propio
        
    return "Otros"

def calcular_fin(evento: EventoAyto) -> datetime | None:
    if evento.hasta == evento.desde:
        return None
    if evento.hasta < evento.desde:
        return evento.hasta + timedelta(days=1)
    return evento.hasta

def elegir_imagen(evento: EventoAyto) -> ImagenAyto | None:
    for imagen in evento.imagenes:
        if imagen.url.lower().endswith(EXTENSIONES_IMAGEN):
            return imagen
        return None

def limpiar_html(html: str) -> str:
    return nh3.clean(
        html,
        tags=ETIQUETAS_PERMITIDAS,
        attributes=ATRIBUTOS_PERMITIDOS,
        url_schemes=ESQUEMAS_URL,
    )

def normalizar(texto: str) -> str:
    descompuesto = unicodedata.normalize("NFKD", texto)
    sin_tildes = "".join(c for c in descompuesto if not unicodedata.combining(c))
    return " ".join(sin_tildes.casefold().split())

def clave_agrupacion(titulo: str, lugar: str, descripcion: str) -> tuple[str, str, str]:
    sin_enlaces = re.sub(r"<a\b[^>]*>.*?</a>", " ", descripcion, flags=re.DOTALL)
    texto = unescape(re.sub(r"<[^>]+>", " ", sin_enlaces))
    return normalizar(titulo), normalizar(lugar), normalizar(texto)

if __name__ == "__main__":
    eventos = leer_fichero(Path(sys.argv[1]))

    print(Counter(elegir_categoria(evento) for evento in eventos))

    for evento in eventos:
        if evento.hasta < evento.desde:
            print(evento.titulo, "|", evento.desde, "->", calcular_fin(evento))

    print("Sin imagen:", sum(elegir_imagen(evento) is None for evento in eventos))

    prueba = '<p onclick="robar()">Hola<script>alert(1)</script> <a href="javascript:alert(1)">enlace</a></p>'
    print(limpiar_html(prueba))

    claves = {
        clave_agrupacion(e.titulo, e.lugar.nombre, limpiar_html(e.cuerpo_html))
        for e in eventos
    }

    print(len(eventos), "elementos ->", len(claves), "eventos")
    