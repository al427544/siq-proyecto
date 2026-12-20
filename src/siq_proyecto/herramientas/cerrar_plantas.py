"""Módulo 2 · sesión 9: cierre de plantas, con y sin coste fijo."""

from siq_proyecto import abastecimiento
from siq_proyecto.contexto import calcular, herramienta


@herramienta
def cerrar_plantas(n_plantas: int, con_coste_fijo: bool = False) -> dict:
    """Qué plantas dejar abiertas (`n_plantas`) con el menor coste, con o sin costes fijos.

    Puede haber óptimos alternativos: otras plantas abiertas con el mismo coste.
    """
    return calcular(abastecimiento.cerrar_plantas, n_plantas,
                    con_coste_fijo=con_coste_fijo)