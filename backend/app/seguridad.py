# Todo lo relacionado con la seguridad: desde contraseñas hasta tokens
import secrets

from fastapi import Header, HTTPException, status
from pwdlib import PasswordHash
from .config import settings

# Herramienta para hacer los hashes. recomended() usa Argon2 con ajustes seguros
hasheador = PasswordHash.recommended()

# Convierte la contraseña en un hash
# Lleva una sal aleatoria, por lo que cada hash es distinto, incluso
# si la contraseña es la misma
def hashear_contrasena(contrasena: str) -> str:
    return hasheador.hash(contrasena)

# Comprueba que la petición trae la cabecera 'X-Token-Importacion'
# con la clave secreta del .env
# Es una 'dependencia' de FastAPI: una función que se ejecuta antes de 
# la ruta. Si la lanza un error, la ruta no llega a ejecutarse
def verificar_token(x_token_importacion: str | None = Header(default=None)) -> None:
    # Si no mandan la cabcera, o la clave no coincide, cortamos con un 401
    # compare_digest compara las dos claves tardando siempre lo mismo, así 
    # nadie puede ir adivinando la clave letra a letra midiendo el tiempo de respuesta
    # Las pasamos a bytes con .encode() porque compare_digest con texto solo admite caracteres ASCII
    if x_token_importacion is None or not secrets.compare_digest(
        x_token_importacion.encode(), settings.token_importacion.encode()
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token de importación incorrecto o ausente",
        )