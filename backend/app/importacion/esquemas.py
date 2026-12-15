# Esquemas (modelos de pydantic) que describen cómo viene el JSON del Ayuntamiento de Jerez.
# Pydantic lee el JSON, comprueba que cada campo existe y tiene el tipo correcto, y nos lo da como objetos de Python.
# Los campos del JSON vienen en inglés y empiezan en mayúscula (Title, From...). Con Field(alias=...) les ponemos
# nuestro nombre en español para trabajar más cómodos. 'Ayto' = Ayuntamiento.
from pydantic import AwareDatetime, BaseModel, Field, TypeAdapter

# Una imagen del evento: su URL y su texto alternativo.
class ImagenAyto(BaseModel):
    url: str = Field(alias="Url")
    texto_alt: str = Field(alias="Alternative")

# Una categoría tal y como la llama el Ayuntamiento (luego la traducimos a las nuestras en transformar.py).
class CategoriaAyto(BaseModel):
    nombre: str = Field(alias="Name")

# El sitio donde se celebra el evento.
# OJO: en el JSON del Ayuntamiento los nombres vienen 'cruzados': el campo Address trae el NOMBRE del sitio (ej. 'Teatro Villamarta')
# y el campo Title trae la calle. Por eso nombre usa alias Address y direccion usa alias Title. Es a propósito, no es un fallo.
class LugarAyto(BaseModel):
    nombre: str = Field(alias="Address")
    direccion: str = Field(alias="Title")
    latitud: float = Field(alias="Latitude")
    longitud: float = Field(alias="Longitude")

# Un evento tal y como viene en el JSON. Ojo: en el JSON del Ayuntamiento cada fecha de un mismo evento es un registro distinto
# (con su propio Id), así que luego hay que agruparlos (ver clave_agrupacion en transformar.py).
class EventoAyto(BaseModel):
    # Id del registro en el Ayuntamiento. Nos sirve para reconocerlo cuando reimportamos.
    id_externo: int = Field(alias="Id")
    titulo: str = Field(alias="Title")
    # Texto corto de resumen. Puede venir vacío (None).
    subtitulo: str | None = Field(alias="Short")
    # Enlace a la página del evento en la web del Ayuntamiento.
    url: str = Field(alias="Url")
    imagenes: list[ImagenAyto] = Field(alias="Images")
    categorias: list[CategoriaAyto] = Field(alias="Categories")
    # Descripción completa en HTML (hay que limpiarla antes de guardarla).
    cuerpo_html: str = Field(alias="BodyText")
    lugar: LugarAyto = Field(alias="Location")
    # AwareDatetime = fecha y hora CON zona horaria (pydantic rechaza las que no la traigan).
    # desde / hasta = inicio y fin de la sesión; modificado = última modificación en el Ayuntamiento.
    desde: AwareDatetime = Field(alias="From")
    hasta: AwareDatetime = Field(alias="Until")
    modificado: AwareDatetime = Field(alias="LastMod")

# TypeAdapter nos permite validar algo que no es una clase, en este caso una LISTA de EventoAyto.
# Como el JSON del Ayuntamiento es una lista de eventos, así lo leemos entero de golpe (lista_eventos.validate_json(...)).
lista_eventos = TypeAdapter(list[EventoAyto])