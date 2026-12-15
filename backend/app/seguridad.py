# Aquí va la comprobación de seguridad de las rutas que modifican datos
# Es una 'dependencia' de FastAPI: una función que se ejecuta antes de la ruta. Si la lanza un error, la ruta no llega a ejecutarse
import secrets

from fastapi import Header, HTTPException, status
from .config import settings

# Comprueba que la petición trae la cabecera 'X-Token-Importacion' con la clave secreta del .env
# FastAPI convierte solo el nombre del parámetro: x_token_importación pasa a ser la cabecera X-Token_Importacion
# Ponemos default=None para que, si no viene la cabecera, respondamos nosotros con un 401 claro en vez del error genérico 422 de FastAPI
def verificar_token(x_token_importacion: str | None = Header(default=None)) -> None:
    # Si no mandan la cabcera, o la clave no coincide, cortamos con un 401
    # compare_digest compara las dos claves tardando siempre lo mismo, así nadie puede ir adivinando la clave letra a letra midiendo el tiempo de respuesta
    # Las pasamos a bytes con .encode() porque compare_digest con texto solo admite caracteres ASCII
    if x_token_importacion is None or not secrets.compare_digest(
        x_token_importacion.encode(), settings.token_importacion.encode()
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token de importación incorrecto o ausente",
        )