# Rutas de las cuentas.
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.esquemas_usuarios import RegistroEntrada, UsuarioSalida
from app.models import Usuario
from app.seguridad import hashear_contrasena

router = APIRouter(prefix="/auth", tags=["Cuentas"])

# status_code=201 significa que la cuenta se ha creado
@router.post("/registro", response_model=UsuarioSalida, status_code=status.HTTP_201_CREATED)
def registrar(datos: RegistroEntrada, db: Session = Depends(get_db)):
    usuario = Usuario(
        nombre=datos.nombre,
        email=datos.email,
        # Solo se guarda el hash, la contraseña se pierde al terminar
        # la petición
        hash_contrasena = hashear_contrasena(datos.contrasena),
        rol=datos.rol,
        tipo_organizador=datos.tipo_organizador,
    )
    db.add(usuario)

    # El correo es único en la tabla. Si ya existe, la base de datos
    # rechaza el registro

    # No miro antes si el correo existe, dos registros a la vez podrían
    # pasar esa comprobación. Dejar que decida la base de datos es más
    # corto y más seguro
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya hay una cuenta con ese correo",
        ) from error

    return usuario