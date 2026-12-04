from graphlib import CycleError, TopologicalSorter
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

def validar(proyecto: Proyecto) -> list[str]:
    """Devuelve la lista de errores; vacía si el proyecto es coherente."""
    errores = []
    ids = [a.id for a in proyecto.actividades]
    errores += [f"Actividad repetida: {i}" for i in sorted({i for i in ids if ids.count(i) > 1})]
    for a in proyecto.actividades:
        errores += [
            f"{a.id}: el precedente {p} no existe" for p in a.precedentes if p not in ids
        ]
        if a.reduccion_max > a.duracion:
            errores.append(f"{a.id}: reduccion_max mayor que la duración")    
        try:
            grafo = {a.id: {p for p in a.precedentes if p in ids} for a in proyecto.actividades}
            TopologicalSorter(grafo).prepare()
        except CycleError as e:
            errores.append(f"Ciclo en las precedencias: {e.args[1]}")    
    ab = proyecto.abastecimiento
    if ab:
        # De cada localización candidata solo se construye un tamaño: cuenta el mayor.
        por_localizacion: dict[str, float] = {}
        for c in ab.candidatos:
            por_localizacion[c.localizacion] = max(por_localizacion.get(c.localizacion, 0), c.capacidad)
        capacidad = sum(o.capacidad for o in ab.origenes) + sum(por_localizacion.values())
        if capacidad < sum(d.demanda for d in ab.destinos):
            errores.append("La capacidad total de los orígenes y candidatos no cubre la demanda")
        origenes = [o.id for o in ab.origenes] + [c.id for c in ab.candidatos]
        for o in origenes:
            errores += [
                f"Falta el coste de transporte {o} -> {d.id}"
                for d in ab.destinos
                if d.id not in ab.coste_transporte.get(o, {})
            ]
    return errores