# Esquemas de las cuentas, lo que nos manda el frontend al registrarse
# y lo que le devolvemos
from typing import Annotated, Literal
from pydantic import BaseModel, EmailStr, Field, StringConstraints, field_validator, model_validator
from app.esquemas import EsquemaSalida
from app.models import Rol

# A los textos obligatorios le quitamos los espacios en los extremos y
# comprobamos que no queden vacíos
# Los máximos son los mismos que los de las columnas de la tabla
Nombre = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
TipoOrganizador = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)]

# Datos del formulario de registro (Entrada)
class RegistroEntrada(BaseModel):
    nombre: Nombre
    # EmailStr comprueba que tiene forma de correo
    email: EmailStr
    # La contraseña no se recorta: los espacios cuentan
    contrasena: str = Field(min_length=8, max_length=128)
    # SOlo se admiten rol de usuario o organizador, si alguien introduce
    # 'admin', la API lo rechaza
    rol: Literal[Rol.USUARIO, Rol.ORGANIZADOR]
    tipo_organizador: TipoOrganizador | None = None

    # El correo se guarda en minúsculas, para que non haya dos correos
    # iguales que solo se diferencien en las mayúsculas
    @field_validator("email")
    @classmethod
    def email_en_minusculas(cls, email: str) -> str:
        return email.lower()

    # Se ejecuta cuando ya se han validado todos los campos
    @model_validator(mode="after")
    def revisar_tipo(self):
        if self.rol == Rol.ORGANIZADOR and self.tipo_organizador is None:
            raise ValueError("Falta el tipo de local o grupo")
        # Un usuario normal no tiene tipo
        if self.rol == Rol.USUARIO:
            self.tipo_organizador = None
        return self

# Lo que devolvemos de una cuenta (Salida). Nunca se incluye
# la contrasena ni el hash
class UsuarioSalida(EsquemaSalida):
    id: int
    nombre: str
    email: str
    rol: Rol
    tipo_organizador: str | None