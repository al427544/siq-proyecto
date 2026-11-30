from pathlib import Path

import yaml
from pydantic import BaseModel, Field


class Actividad(BaseModel):
    id: str
    nombre: str | None = None  # qué es, en palabras: así la entiende el asistente
    precedentes: list[str] = []
    duracion: int = Field(ge=0)
    reduccion_max: int = Field(0, ge=0)  # días que se pueden reducir como máximo
    coste: float = 0
    coste_reduccion: float = 0  # coste añadido por reducir reduccion_max días
    recurso: float = 0
    duracion_opt: int | None = None  # solo para simular_plazo
    duracion_pes: int | None = None

class Origen(BaseModel):
    id: str
    capacidad: float
    coste_fijo: float = 0

class Destino(BaseModel):
    id: str
    demanda: float

class Candidato(BaseModel):
    id: str
    localizacion: str  # dos tamaños de la misma localización no pueden construirse a la vez
    coste: float
    capacidad: float
    mantenimiento: float = 0

class Abastecimiento(BaseModel):
    origenes: list[Origen] = []
    destinos: list[Destino] = []
    # coste por unidad, origen -> destino; los candidatos usan su id como origen
    coste_transporte: dict[str, dict[str, float]] = {}
    candidatos: list[Candidato] = []

class Proyecto(BaseModel):
    nombre: str
    unidad_tiempo: str = "días"
    moneda: str = "€"
    actividades: list[Actividad] = []
    abastecimiento: Abastecimiento | None = None

def cargar(ruta: Path) -> Proyecto:
    texto = Path(ruta).read_text(encoding="utf-8")
    return Proyecto.model_validate(yaml.safe_load(texto))

def guardar(proyecto: Proyecto, ruta: Path) -> None:
    datos = proyecto.model_dump(exclude_none=True)
    texto = yaml.safe_dump(datos, allow_unicode=True, sort_keys=False)
    Path(ruta).write_text(texto, encoding="utf-8")