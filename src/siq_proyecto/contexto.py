"""Estado compartido y utilidades que usan todas las herramientas del servidor."""

import os
from pathlib import Path

from mcp.server.mcpserver import MCPServer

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