# Segundo paso del importador: funciones que 'limpian' y adaptan los datos del Ayuntamiento a lo que necesitamos
# (elegir categoría, calcular la fecha de fin, escoger la imagen, limpiar el HTML y agrupar las sesiones de un mismo evento).
# Todas son funciones puras: reciben datos y devuelven datos, no tocan la base de datos.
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

# Traducción de las categorías del Ayuntamiento a las nuestras, EN ORDEN DE PRIORIDAD: (nombre del Ayuntamiento, nombre nuestro).
# Un evento puede traer varias categorías del Ayuntamiento y nos quedamos con la primera de esta lista que coincida.
# Ej: si un evento es 'Teatro' e 'Infantil' a la vez, gana 'Teatro' porque va antes.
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

# Solo aceptamos imágenes con estas extensiones (así descartamos otros formatos o enlaces que no son una foto).
EXTENSIONES_IMAGEN = (".jpg", ".jpeg", ".png")

# Lista blanca para limpiar el HTML de las descripciones: solo dejamos estas etiquetas (párrafos, negritas, listas, enlaces, títulos...).
# Todo lo demás (scripts, iframes, estilos...) se elimina. Es por seguridad, para evitar ataques XSS
# (que alguien cuele código malicioso en una descripción y se ejecute en el navegador de quien la vea).
ETIQUETAS_PERMITIDAS = {
    "p", "br", "hr", "strong", "b", "em", "i", "u",
    "ul", "ol", "li", "a", "h2", "h3", "h4", "h5", "blockquote",
}

# Atributos permitidos en cada etiqueta: en los enlaces <a> solo dejamos href (la dirección) y title.
# Se quitan cosas peligrosas como onclick.
ATRIBUTOS_PERMITIDOS = {"a": {"href", "title"}
}

# Tipos de enlace permitidos: web (http/https), correo (mailto) y teléfono (tel). Así bloqueamos enlaces peligrosos tipo javascript:...
ESQUEMAS_URL = {"http", "https", "mailto", "tel"}

# Decide qué categoría nuestra le toca a un evento: recorre la lista de prioridades y devuelve la primera que coincida.
# Si no coincide ninguna, devuelve 'Otros'.
def elegir_categoria(evento: EventoAyto) -> str:
    # Pasamos los nombres de las categorías del evento a un conjunto (set), que es muy rápido para preguntar si un nombre está dentro.
    nombres = {categoria.nombre for categoria in evento.categorias}
    for nombre_ayto, nombre_propio in PRIORIDAD_CATEGORIAS:
        if nombre_ayto in nombres:
            return nombre_propio
        
    # Si no ha coincidido ninguna, va a la categoría comodín.
    return "Otros"

# Calcula la fecha de fin de la sesión:
# - Si 'hasta' es igual que 'desde', realmente no hay hora de fin -> devolvemos None.
# - Si 'hasta' es ANTES que 'desde' (parece pensado para eventos que acaban de madrugada), le sumamos un día al fin.
# - En cualquier otro caso devolvemos 'hasta' tal cual.
def calcular_fin(evento: EventoAyto) -> datetime | None:
    if evento.hasta == evento.desde:
        return None
    if evento.hasta < evento.desde:
        return evento.hasta + timedelta(days=1)
    return evento.hasta

# Devuelve la primera imagen del evento cuya URL acabe en jpg/jpeg/png (con lower() para que no importen las mayúsculas).
# Si ninguna sirve, devuelve None.
def elegir_imagen(evento: EventoAyto) -> ImagenAyto | None:
    for imagen in evento.imagenes:
        if imagen.url.lower().endswith(EXTENSIONES_IMAGEN):
            return imagen
    return None

# Limpia el HTML de una descripción con nh3 (librería de sanitizado): borra las etiquetas, atributos y enlaces que no estén en las listas permitidas de arriba.
def limpiar_html(html: str) -> str:
    return nh3.clean(
        html,
        tags=ETIQUETAS_PERMITIDAS,
        attributes=ATRIBUTOS_PERMITIDOS,
        url_schemes=ESQUEMAS_URL,
    )

# Deja un texto 'normalizado' para poder compararlo sin que importen las tildes, las mayúsculas ni los espacios de más.
# Ej: '  Plaza  ARENAL ' y 'plaza arenal' dan el mismo resultado.
def normalizar(texto: str) -> str:
    # NFKD separa cada letra de su tilde (la 'é' pasa a ser 'e' + el acento suelto).
    descompuesto = unicodedata.normalize("NFKD", texto)
    # Nos quedamos solo con los caracteres que NO son marcas de acento, o sea, quitamos las tildes.
    sin_tildes = "".join(c for c in descompuesto if not unicodedata.combining(c))
    # casefold() lo pasa a minúsculas (mejor que lower()). split() + join deja un solo espacio entre palabras y quita los de los extremos.
    return " ".join(sin_tildes.casefold().split())

# Crea la 'clave' que identifica a un evento: (título, lugar, descripción), los tres normalizados.
# Si dos registros del Ayuntamiento tienen la misma clave, son el MISMO evento en distintas fechas,
# así que serán sesiones del mismo evento. En la descripción quitamos antes enlaces y etiquetas HTML para comparar solo el texto.
def clave_agrupacion(titulo: str, lugar: str, descripcion: str) -> tuple[str, str, str]:
    # Quitamos los enlaces <a>...</a> enteros (con su texto incluido) para que no cuenten al comparar.
    # re.DOTALL hace que el punto también case con los saltos de línea.
    sin_enlaces = re.sub(r"<a\b[^>]*>.*?</a>", " ", descripcion, flags=re.DOTALL)
    # Quitamos el resto de etiquetas HTML (cambiándolas por un espacio) y convertimos las entidades (como &amp;) a texto normal.
    texto = unescape(re.sub(r"<[^>]+>", " ", sin_enlaces))
    return normalizar(titulo), normalizar(lugar), normalizar(texto)

# Bloque de pruebas: solo se ejecuta si lanzamos el archivo directamente con un JSON de argumento
# (por ejemplo: python -m app.importacion.transformar fichero.json). Enseña resultados por pantalla para ver que las funciones van bien.
if __name__ == "__main__":
    eventos = leer_fichero(Path(sys.argv[1]))

    # Cuántos eventos hay en cada una de nuestras categorías.
    print(Counter(elegir_categoria(evento) for evento in eventos))

    # Enseñamos los eventos cuyo fin es anterior al inicio, junto con el fin que les calcula calcular_fin().
    for evento in eventos:
        if evento.hasta < evento.desde:
            print(evento.titulo, "|", evento.desde, "->", calcular_fin(evento))

    # Cuántos eventos se quedan sin ninguna imagen válida.
    print("Sin imagen:", sum(elegir_imagen(evento) is None for evento in eventos))

    # Prueba de seguridad: HTML con un onclick, un <script> y un enlace javascript:.
    # Al limpiarlo debería quedar solo el texto y el enlace sin lo peligroso.
    prueba = '<p onclick="robar()">Hola<script>alert(1)</script> <a href="javascript:alert(1)">enlace</a></p>'
    print(limpiar_html(prueba))

    # Calculamos la clave de agrupación de cada evento. Al ser un set (conjunto), las claves repetidas se quedan en una sola.
    claves = {
        clave_agrupacion(e.titulo, e.lugar.nombre, limpiar_html(e.cuerpo_html))
        for e in eventos
    }

    # Comparamos cuántos registros trae el JSON con cuántos eventos distintos salen tras agrupar.
    print(len(eventos), "elementos ->", len(claves), "eventos")
    