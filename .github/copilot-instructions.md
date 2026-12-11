# siq-proyecto

Servidor MCP de planificación industrial, en Python con uv.


## Código

- Ejecuta siempre con `uv run`; los tests, con `uv run pytest`.
- Cada herramienta va en su propio fichero de `src/siq_proyecto/herramientas/`, con `@herramienta`, y tiene su test en `tests/`.
- Las herramientas devuelven un diccionario con `resumen`, y los errores con `error(...)` de `contexto.py`. Nunca uses `print` en una herramienta.
- La librería es mcp 2.x: `from mcp.server.mcpserver import MCPServer`, no `FastMCP`.

## Proyectos

- Las actividades de `proyectos/*.yaml` se cambian con las herramientas del servidor `siq-proyecto`, no editando el fichero: así se validan antes de guardar.
- El abastecimiento no tiene herramienta: se edita en el YAML y, después, se vuelve a cargar el proyecto con `cargar_proyecto`.
- Las duraciones van siempre en días.
