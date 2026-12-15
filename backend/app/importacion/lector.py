# Primer paso del importador: lee el JSON descargado del Ayuntamiento y lo convierte en una lista de objetos EventoAyto ya validados.
# Aquí todavía no se toca la base de datos.
import sys
from pathlib import Path

from app.importacion.esquemas import EventoAyto, lista_eventos

# Recibe la ruta del JSON y devuelve la lista de eventos.
# Si el JSON está mal formado o le falta algún campo, pydantic lanza un error de validación.
def leer_fichero(ruta: Path) -> list[EventoAyto]:
    # utf-8-sig = utf-8 pero quitando el BOM (un carácter invisible que algunos programas ponen al principio del fichero y que rompería el JSON).
    contenido = ruta.read_text(encoding="utf-8-sig")
    # Comprueba el JSON y lo convierte a objetos de Python en un solo paso.
    return lista_eventos.validate_json(contenido)

# Este bloque solo se ejecuta si lanzamos el archivo directamente (por ejemplo: python -m app.importacion.lector fichero.json, desde backend).
# Es una prueba rápida: lee el fichero e imprime cuántos elementos hay y los datos del primero.
if __name__ == "__main__":
    eventos = leer_fichero(Path(sys.argv[1]))
    print(f"{len(eventos)} elementos leidos")
    # Cogemos el primer evento para comprobar que los datos se han leído bien.
    primero = eventos[0]
    print(primero.id_externo, primero.titulo)
    print(primero.lugar.nombre, "|", primero.lugar.direccion)
    print(primero.desde, "->", primero.hasta)