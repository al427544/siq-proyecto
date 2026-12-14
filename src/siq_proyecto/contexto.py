"""Estado compartido y utilidades que usan todas las herramientas del servidor."""

import os
from pathlib import Path

from mcp.server.mcpserver import MCPServer

from siq_proyecto import modelo
from siq_proyecto.modelo import Proyecto

mcp = MCPServer("siq025")

# Carpeta que contiene `proyectos/`: la raíz del repositorio (los tests la cambian).
BASE = Path(os.environ.get("SIQ025_BASE", Path(__file__).parents[2]))
# Estado: proyecto activo y su ruta (None si no hay ninguno cargado). Se leen como `contexto.ACTIVO`.
ACTIVO: Proyecto | None = None
RUTA: Path | None = None

def herramienta(fn):
    """Decorador: registra la función como herramienta MCP (nombre y descripción: los suyos)."""
    return mcp.tool()(fn)


def error(msg: str, **extra) -> dict:
    return {"error": msg, "resumen": f"Error: {msg}", **extra}

def calcular(fn, *args, **kw) -> dict:
    """Valida el proyecto activo y ejecuta un cálculo sin modificarlo."""
    if ACTIVO is None:
        return error("No hay proyecto cargado; usa cargar_proyecto primero")
    errores = modelo.validar(ACTIVO)
    if errores:
        return error("El proyecto no es válido", errores=errores)
    try:
        return fn(ACTIVO.model_copy(deep=True), *args, **kw)
    except ValueError as e:
        return error(str(e))