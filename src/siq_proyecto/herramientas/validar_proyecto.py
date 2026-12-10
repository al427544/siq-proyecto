"""Módulo 2 · sesión 6: validación del proyecto activo."""

from siq_proyecto import contexto, modelo
from siq_proyecto.contexto import error, herramienta


@herramienta
def validar_proyecto() -> dict:
    """Comprueba la coherencia del proyecto activo (precedentes inexistentes, ciclos, reducciones...)."""
    if contexto.ACTIVO is None:
        return error("No hay proyecto cargado; usa cargar_proyecto primero")
    errores = modelo.validar(contexto.ACTIVO)
    return {"valido": not errores, "errores": errores,
            "resumen": "Proyecto válido" if not errores else f"{len(errores)} error(es)"}