"""Módulo 2 · sesión 6: cambios en una actividad, validados antes de guardar."""

from siq_proyecto import contexto, modelo
from siq_proyecto.contexto import error, herramienta
from siq_proyecto.modelo import Actividad


@herramienta
def modificar_actividad(id: str, nombre: str | None = None, duracion: int | None = None,
                        precedentes: list[str] | None = None, reduccion_max: int | None = None,
                        coste: float | None = None, coste_reduccion: float | None = None,
                        recurso: float | None = None, duracion_opt: int | None = None,
                        duracion_pes: int | None = None) -> dict:
    """Actualiza parcialmente una actividad del proyecto activo; si no existe la crea (entonces
    `duracion` es obligatoria; `nombre` dice qué es, en palabras). Solo se cambian los campos
    indicados. Si el resultado no es válido (precedente inexistente, ciclo...) no se guarda nada
    y se devuelven los errores."""
    if contexto.ACTIVO is None:
        return error("No hay proyecto cargado; usa cargar_proyecto primero")
    cambios = {k: v for k, v in dict(
        nombre=nombre, duracion=duracion, precedentes=precedentes, reduccion_max=reduccion_max,
        coste=coste, coste_reduccion=coste_reduccion, recurso=recurso, duracion_opt=duracion_opt,
        duracion_pes=duracion_pes).items() if v is not None}
    nuevo = contexto.ACTIVO.model_copy(deep=True)
    actual = next((a for a in nuevo.actividades if a.id == id), None)
    try:
        if actual is None:
            if duracion is None:
                return error(f"La actividad {id} no existe: para crearla indica `duracion`")
            nuevo.actividades.append(Actividad(id=id, **cambios))
        else:
            nuevo.actividades[nuevo.actividades.index(actual)] = Actividad(
                **{**actual.model_dump(), **cambios})
    except ValueError as e:
        return error(str(e))
    errores = modelo.validar(nuevo)
    if errores:
        return error("El resultado no sería válido; no se ha guardado nada", errores=errores)
    modelo.guardar(nuevo, contexto.RUTA)
    contexto.ACTIVO = nuevo
    hecha = next(a for a in nuevo.actividades if a.id == id)
    return {"resumen": f"Actividad {id} {'creada' if actual is None else 'modificada'} y guardada",
            "actividad": hecha.model_dump(exclude_none=True)}