"""Módulo 2 · sesión 6: carga del proyecto desde su fichero YAML."""

import re

from siq_proyecto import contexto, modelo
from siq_proyecto.contexto import error, herramienta
from siq_proyecto.modelo import Proyecto

_NOMBRE = re.compile(r"[A-Za-z0-9_-]+")


@herramienta
def cargar_proyecto(nombre: str) -> dict:
    """Carga `proyectos/<nombre>.yaml` como proyecto activo; si no existe, crea uno vacío y lo guarda.
    `nombre` solo admite letras, números, guion y guion bajo."""
    if not _NOMBRE.fullmatch(nombre):
        return error("Nombre no válido: solo letras, números, guion y guion bajo")
    ruta = contexto.BASE / "proyectos" / f"{nombre}.yaml"
    try:
        if ruta.exists():
            proyecto, creado = modelo.cargar(ruta), False
        else:
            proyecto, creado = Proyecto(nombre=nombre), True
            ruta.parent.mkdir(parents=True, exist_ok=True)
            modelo.guardar(proyecto, ruta)
    except Exception as e:  # YAML mal formado o datos incoherentes con el modelo
        return error(f"No se pudo cargar {nombre}: {e}")
    contexto.ACTIVO, contexto.RUTA = proyecto, ruta
    return {"resumen": f"Proyecto '{nombre}' {'creado vacío' if creado else 'cargado'} "
                       f"({len(proyecto.actividades)} actividades)", "creado": creado}