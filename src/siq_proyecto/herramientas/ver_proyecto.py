"""Módulo 2 · sesión 6: lectura del proyecto activo."""

from siq_proyecto import contexto
from siq_proyecto.contexto import error, herramienta


@herramienta
def ver_proyecto() -> dict:
    """Muestra el proyecto activo: actividades (duraciones, precedencias, costes) y abastecimiento si existe."""
    activo = contexto.ACTIVO
    if activo is None:
        return error("No hay proyecto cargado; usa cargar_proyecto primero")
    return {"resumen": f"Proyecto '{activo.nombre}': {len(activo.actividades)} actividades"
                       + ("" if activo.abastecimiento is None else ", con abastecimiento"),
            "proyecto": activo.model_dump(exclude_none=True)}