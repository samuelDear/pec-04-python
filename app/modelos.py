# Clases de los items del catalogo
from pydantic import BaseModel, Field
from typing import List, Optional

class CompanyInput(BaseModel):
    """
    Entrada de datos para crear y editar companias
    """
    name: str = Field(max_length = 254, description = "Nombre")

class CategoryInput(BaseModel):
    """
    Entrada de datos para crear y editar categorias
    """
    name: str = Field(max_length = 254, description = "Nombre")
    
    
class VideogameInput(BaseModel):
    """
    Entrada de datos para crear y editar videojuegos del catalogo
    """
    title: str = Field(max_length = 254, description = "Titulo")
    companyid: int = Field(description = "ID de la empresa")
    publishyear: int = Field(ge = 0, description = "Año de publicacion")
    categories: List[int] = Field(description = "Categorias")
    dsc: Optional[str] = Field(description = "Descripcion")
    price: float = Field(ge = 0, description = "Precio")