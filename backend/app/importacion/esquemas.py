from pydantic import AwareDatetime, BaseModel, Field, TypeAdapter

class ImagenAyto(BaseModel):
    url: str = Field(alias="Url")
    texto_alt: str = Field(alias="Alternative")

class CategoriaAyto(BaseModel):
    nombre: str = Field(alias="Name")

class LugarAyto(BaseModel):
    nombre: str = Field(alias="Address")
    direccion: str = Field(alias="Title")
    latitud: float = Field(alias="Latitude")
    longitud: float = Field(alias="Longitude")

class EventoAyto(BaseModel):
    id_externo: int = Field(alias="Id")
    titulo: str = Field(alias="Title")
    subtitulo: str | None = Field(alias="Short")
    url: str = Field(alias="Url")
    imagenes: list[ImagenAyto] = Field(alias="Images")
    categorias: list[CategoriaAyto] = Field(alias="Categories")
    cuerpo_html: str = Field(alias="BodyText")
    lugar: LugarAyto = Field(alias="Location")
    desde: AwareDatetime = Field(alias="From")
    hasta: AwareDatetime = Field(alias="Until")
    modificado: AwareDatetime = Field(alias="LastMod")

lista_eventos = TypeAdapter(list[EventoAyto])