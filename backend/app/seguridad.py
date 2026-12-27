# Todo lo relacionado con la seguridad: desde contraseñas hasta tokens
import secrets
import jwt

from datetime import UTC, datetime, timedelta
from fastapi import Header, HTTPException, status, Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pwdlib import PasswordHash
from sqlalchemy.orm import Session

from .config import settings
from .database import get_db
from .models import Usuario

# Herramienta para hacer los hashes. recomended() usa Argon2 con ajustes seguros
hasheador = PasswordHash.recommended()

# Convierte la contraseña en un hash
# Lleva una sal aleatoria, por lo que cada hash es distinto, incluso
# si la contraseña es la misma
def hashear_contrasena(contrasena: str) -> str:
    return hasheador.hash(contrasena)

# Comprueba si la contraseña de entrada corresponde al hash almacenado
# El hash no se puede deshacer, por lo que verify vuelve a calcularlo
# y lo compara
def comprobar_contrasena(contrasena: str, hash_guardado: str) -> bool:
    return hasheador.verify(contrasena, hash_guardado)

# Forma de firmar el token: la misma clave firma y comprueba
ALGORITMO = "HS256"
# Cuánto dura la sesión abierta, cuando se acaba hace falta
# volver a entrar, lo ponemos a 7 días para que no se haga demasiado pesado
DURACION_SESION = timedelta(days=7)

# Crea el token que identifica a cada cuenta
# Va firmado pero no cifrado, cualquiera puede leer lo que lleva, pero
# no cambiarlo. Por eso lleva solo id y caducidad
def crear_token(id_usuario: int) -> str:
    datos = {
        # sub almacena de quién es el token
        "sub": str(id_usuario),
        # exp es la fecha de caducidad
        "exp": datetime.now(UTC) + DURACION_SESION,
    }
    return jwt.encode(datos, settings.clave_jwt, algorithm=ALGORITMO)

# Lee la cabecera 'Authorization: Bearer <token>'
# Con auto_error=False, si falta no responde él: lo hacemos nosotros,
# para dar siempre el mismo error
lector_bearer = HTTPBearer(auto_error=False)

# Devuelve la cuenta que hace la petición. Si el token no sirve, responde
# con un 401 y la ruta no llega a ejecutarse
def usuario_actual(
    credenciales: HTTPAuthorizationCredentials | None = Depends(lector_bearer),
    db: Session = Depends(get_db),
) -> Usuario: 
    no_autorizado = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Sesión no válida o caducada",
        headers={"WWW-Authenticate": "Bearer"},
    )
    # No han mandado token
    if credenciales is None:
        raise no_autorizado

    # decode comprueba la firma y la caducidad
    try:
        datos = jwt.decode(credenciales.credentials, settings.clave_jwt, algorithms=[ALGORITMO])
    except jwt.InvalidTokenError as error:
        raise no_autorizado from error

    # Se busca la cuenta: puede que se haya borrado después de crear el token
    usuario = db.get(Usuario, int(datos["sub"]))
    if usuario is None:
        raise no_autorizado
    return usuario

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