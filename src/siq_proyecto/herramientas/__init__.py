"""Cada módulo de este paquete define una herramienta MCP. Al importar el paquete se registran
todas (salvo las que empiezan por `_`): añadir una herramienta es añadir un fichero, sin tocar nada más."""

import importlib
import pkgutil

for _m in pkgutil.iter_modules(__path__):
    if not _m.name.startswith("_"):
        importlib.import_module(f"{__name__}.{_m.name}")