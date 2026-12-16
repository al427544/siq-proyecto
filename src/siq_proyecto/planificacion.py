"""Planificación del proyecto: el camino crítico, con PuLP."""

import pulp

from siq_proyecto.modelo import Proyecto


def camino_critico(p: Proyecto) -> dict:
    """Duración mínima, holguras y actividades críticas (CPM)."""
    d = {a.id: a.duracion for a in p.actividades}
    m = pulp.LpProblem("camino_critico", pulp.LpMinimize)
    s = m.add_variable_dict("s", (list(d),), lowBound=0)
    T = m.add_variable("T", lowBound=0)
    m += T
    for a in p.actividades:
        for i in a.precedentes:
            m += s[a.id] >= s[i] + d[i]
        m += T >= s[a.id] + d[a.id]
    m.solve(pulp.HiGHS(msg=False))
    duracion = round(T.value())

    # ES: cada actividad lo antes posible; LS: lo más tarde sin alargar el proyecto
    m += T <= duracion
    m.setObjective(pulp.lpSum(s.values()))
    m.solve(pulp.HiGHS(msg=False))
    es = {j: round(s[j].value()) for j in d}
    m.sense = pulp.LpMaximize
    m.solve(pulp.HiGHS(msg=False))
    ls = {j: round(s[j].value()) for j in d}
    acts = {j: {"es": es[j], "ef": es[j] + d[j], "ls": ls[j], "lf": ls[j] + d[j],
                "holgura": ls[j] - es[j]} for j in d}
    criticas = sorted((j for j in d if acts[j]["holgura"] == 0),
                      key=lambda j: (es[j], acts[j]["ef"]))

    u = p.unidad_tiempo
    holguras = ", ".join(f"{j} {v['holgura']}" for j, v in acts.items() if v["holgura"])
    resumen = (f"Duración mínima {duracion} {u}. Camino crítico: {' -> '.join(criticas)}. "
               f"Con holgura: {holguras or 'ninguna'}.")
    modelo = (
        "Variables: s_j >= 0, inicio de la actividad j; T, fin del proyecto.\n"
        "Formulación (PL): min T  s.a.  s_j >= s_i + d_i (i precede a j), "
        "T >= s_j + d_j.\n"
        "ES: min sum_j s_j con T <= duración; LS: max sum_j s_j con T <= duración.\n"
        f"Lectura: {resumen}"
    )
    return {"duracion": duracion, "actividades": acts, "criticas": criticas,
            "modelo": modelo, "resumen": resumen}