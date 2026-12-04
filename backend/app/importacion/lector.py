import sys
from pathlib import Path

from app.importacion.esquemas import EventoAyto, lista_eventos

def leer_fichero(ruta: Path) -> list[EventoAyto]:
    contenido = ruta.read_text(encoding="utf-8-sig")
    return lista_eventos.validate_json(contenido)

if __name__ == "__main__":
    eventos = leer_fichero(Path(sys.argv[1]))
    print(f"{len(eventos)} elementos leidos")
    primero = eventos[0]
    print(primero.id_externo, primero.titulo)
    print(primero.lugar.nombre, "|", primero.lugar.direccion)
    print(primero.desde, "->", primero.hasta)