"""Abastecimiento: el problema del transporte, con PuLP."""

import pulp

from siq_proyecto.modelo import Proyecto


def transporte(p: Proyecto) -> dict:
    """Envíos de coste mínimo desde los orígenes hasta los destinos."""
    ab = p.abastecimiento
    if ab is None:
        raise ValueError("El proyecto no tiene datos de abastecimiento")
    plantas = {o.id: o.capacidad for o in ab.origenes}
    clientes = {d.id: d.demanda for d in ab.destinos}
    c = ab.coste_transporte
    m = pulp.LpProblem("transporte", pulp.LpMinimize)
    x = m.add_variable_dict("x", (list(plantas), list(clientes)), lowBound=0)
    m += pulp.lpSum(c[i][j] * x[i, j] for i in plantas for j in clientes)
    for i in plantas:
        m += pulp.lpSum(x[i, j] for j in clientes) <= plantas[i]
    for j in clientes:
        m += pulp.lpSum(x[i, j] for i in plantas) >= clientes[j]
    if not m.solve(pulp.HiGHS(msg=False)).has_solution:
        raise ValueError("Problema de transporte infactible (capacidad insuficiente)")
    coste = round(pulp.value(m.objective), 6)
    flujos = {}
    for (i, j), v in x.items():
        if v.value() > 1e-6:  # solo los envíos que no son cero
            flujos.setdefault(i, {})[j] = round(v.value(), 6)
    envios = "; ".join(f"{i}->{j}: {q:g}" for i, f in flujos.items() for j, q in f.items())
    modelo = (
        "Variables: x_ij >= 0, unidades enviadas del origen i al destino j.\n"
        "Formulación (PL): min sum_ij c_ij x_ij  s.a.  sum_j x_ij <= capacidad_i (cada origen), "
        "sum_i x_ij >= demanda_j (cada destino), x_ij >= 0.\n"
        f"Lectura: coste mínimo {coste:g} {p.moneda}; flujos no nulos: {envios}."
    )
    return {
        "coste": coste,
        "flujos": flujos,
        "modelo": modelo,
        "resumen": f"Coste mínimo de transporte: {coste:g} {p.moneda}, con los envíos {envios}.",
    }