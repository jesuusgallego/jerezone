# Segundo paso del importador: descarga el JSON de eventos desde la API del Ayuntamiento
# Aquí solo bajamos el texto. De validarlo se encarga lector.py y de guardarlo guardar.py

import httpx
from app.config import settings
from app.importacion.lector import leer_json

# Error propio para cuando falla la descarga
# Creamos uno propio para que el endpoint pueda distinguirlo de otros fallos y contestar con un mensaje claro
class ErrorDescarga(Exception):
    pass

# Descarga el JSON de la URL configurada en el .env y lo devuelve como texto, listo para pasárselo a leer_json
def descargar_json() -> str:
    # Si no hay URL configurada, paramos ya con un mensaje que explique qué falta
    if not settings.url_ayuntamiento:
        raise ErrorDescarga("No hay URL del Ayuntamiento configurada (URL_AYUNTAMIENTO en el .env)")

    try:
        # timeout de 30 segundos. Por si la API del Ayuntamiento tarda
        respuesta = httpx.get(settings.url_ayuntamiento, timeout=30)
        # Si el servidor contesta con un error esto lana una excepción en vez de seguir con una respuesta vacía
        respuesta.raise_for_status()
    except httpx.HTTPError as error:
        # Juntamos todos los fallos de red/HTTP en nuestro error propio y guardamos el original ('from error') por si hay que depurar
        raise ErrorDescarga(f"No se pudo descargar el JSON del Ayuntamiento: {error}") from error

    # La respuesta llega en bytes. Los decodificamos como utf-8-sig para quitar el BOM si lo tuviera y tener el texto limpio
    return respuesta.content.decode("utf-8-sig")


# Prueba rápida desde la terminal:
# descarga el JSON, lo leer con leer_json y dice cuántos caracteres y cuántos eventos tiene
if __name__ == "__main__":
    contenido = descargar_json()
    print(len(contenido), "caracteres descargados")
    print(len(leer_json(contenido)), "elementos leídos")