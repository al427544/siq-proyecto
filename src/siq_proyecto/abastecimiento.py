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

def cerrar_plantas(p: Proyecto, n_plantas: int, con_coste_fijo: bool = False) -> dict:
    """Qué plantas dejar abiertas (n_plantas) con el menor coste, con o sin costes fijos."""
    ab = p.abastecimiento
    if ab is None:
        raise ValueError("El proyecto no tiene datos de abastecimiento")
    plantas = {o.id: o.capacidad for o in ab.origenes}
    if not (1 <= n_plantas <= len(plantas)):
        raise ValueError(f"n_plantas debe estar entre 1 y {len(plantas)}")
    clientes = {d.id: d.demanda for d in ab.destinos}
    fijo = {o.id: o.coste_fijo if con_coste_fijo else 0 for o in ab.origenes}
    c = ab.coste_transporte
    m = pulp.LpProblem("cerrar_plantas", pulp.LpMinimize)
    x = m.add_variable_dict("x", (list(plantas), list(clientes)), lowBound=0)
    y = m.add_variable_dict("y", (list(plantas),), cat=pulp.LpBinary)
    m += pulp.lpSum(c[i][j] * x[i, j] for i in plantas for j in clientes) + pulp.lpSum(fijo[i] * y[i] for i in plantas)
    for i in plantas:
        m += pulp.lpSum(x[i, j] for j in clientes) <= plantas[i] * y[i]
    for j in clientes:
        m += pulp.lpSum(x[i, j] for i in plantas) >= clientes[j]
    m += pulp.lpSum(y[i] for i in plantas) == n_plantas
    if not m.solve(pulp.HiGHS(msg=False)).has_solution:
        raise ValueError(f"Con n_plantas = {n_plantas} no se cubre la demanda")
    coste = round(pulp.value(m.objective), 6)
    abiertas = [i for i in plantas if y[i].value() > 0.5]
    flujos = {}
    for (i, j), v in x.items():
        if v.value() > 1e-6:  # solo los envíos que no son cero
            flujos.setdefault(i, {})[j] = round(v.value(), 6)
    envios = "; ".join(f"{i}->{j}: {q:g}" for i, f in flujos.items() for j, q in f.items())
    resumen = (
        f"Coste mínimo con {n_plantas} plantas abiertas"
        f"{' (con costes fijos)' if con_coste_fijo else ''}: "
        f"{coste:g} {p.moneda}. Plantas abiertas: {', '.join(abiertas)}. Envíos: {envios}."
    )
    modelo = (
        "Variables: x_ij >= 0, unidades enviadas del origen i al destino j; "
        "y_i in {0, 1}, 1 si la planta i sigue abierta.\n"
        "Formulación (PLE): min sum_ij c_ij x_ij"
        f"{' + sum_i F_i y_i' if con_coste_fijo else ''}  s.a.  "
        "sum_j x_ij <= capacidad_i * y_i (cada origen), "
        f"sum_i x_ij >= demanda_j (cada destino), sum_i y_i == {n_plantas}.\n"
        f"Lectura: {resumen}"
    )
    return {
        "coste": coste,
        "plantas_abiertas": abiertas,
        "flujos": flujos,
        "modelo": modelo,
        "resumen": resumen,
    }

def localizar_planta(p: Proyecto) -> dict:
    """Qué candidatas construir (localización y tamaño) con el menor coste total."""
    ab = p.abastecimiento
    if ab is None or not ab.candidatos:
        raise ValueError("El proyecto no tiene candidatas para construir plantas")
    candidatas = {cand.id: cand.capacidad for cand in ab.candidatos}
    fijo = {cand.id: cand.coste + cand.mantenimiento for cand in ab.candidatos}
    clientes = {d.id: d.demanda for d in ab.destinos}
    c = ab.coste_transporte
    m = pulp.LpProblem("localizar_planta", pulp.LpMinimize)
    x = m.add_variable_dict("x", (list(candidatas), list(clientes)), lowBound=0)
    y = m.add_variable_dict("y", (list(candidatas),), cat=pulp.LpBinary)
    m += pulp.lpSum(c[k][j] * x[k, j] for k in candidatas for j in clientes) + pulp.lpSum(fijo[k] * y[k] for k in candidatas)
    for k in candidatas:
        m += pulp.lpSum(x[k, j] for j in clientes) <= candidatas[k] * y[k]
    for j in clientes:
        m += pulp.lpSum(x[k, j] for k in candidatas) >= clientes[j]
    por_loc: dict[str, list[str]] = {}
    for cand in ab.candidatos:
        por_loc.setdefault(cand.localizacion, []).append(cand.id)
    for ids in por_loc.values():
        m += pulp.lpSum(y[k] for k in ids) <= 1
    if not m.solve(pulp.HiGHS(msg=False)).has_solution:
        raise ValueError("No se cubre la demanda con las candidatas disponibles")
    coste = round(pulp.value(m.objective), 6)
    elegidas = [k for k in candidatas if y[k].value() > 0.5]
    coste_fijo = round(sum(fijo[k] for k in elegidas), 6)
    flujos = {}
    for (k, j), v in x.items():
        if v.value() > 1e-6:  # solo los envíos que no son cero
            flujos.setdefault(k, {})[j] = round(v.value(), 6)
    envios = "; ".join(f"{k}->{j}: {q:g}" for k, f in flujos.items() for j, q in f.items())
    resumen = (
        f"Coste total mínimo: {coste:g} {p.moneda} "
        f"(fijos: {coste_fijo:g} {p.moneda}). "
        f"Candidatas elegidas: {', '.join(elegidas)}. Envíos: {envios}."
    )
    modelo = (
        "Variables: x_kj >= 0, unidades enviadas de la candidata k al destino j; "
        "y_k in {0, 1}, 1 si se construye la candidata k.\n"
        "Formulación (PLE): min sum_k (coste_k + mantenimiento_k) y_k + sum_kj c_kj x_kj  s.a.  "
        "sum_j x_kj <= capacidad_k * y_k (cada candidata), "
        "sum_k x_kj >= demanda_j (cada destino), "
        "sum_{k in L} y_k <= 1 (cada localización).\n"
        f"Lectura: {resumen}"
    )
    return {
        "coste": coste,
        "candidatas": elegidas,
        "coste_fijo": coste_fijo,
        "flujos": flujos,
        "modelo": modelo,
        "resumen": resumen,
    }