from pathlib import Path

import pytest

from siq_proyecto.abastecimiento import transporte, cerrar_plantas, localizar_planta
from siq_proyecto.modelo import cargar

PROYECTOS = Path(__file__).parent.parent / "proyectos"


def test_transporte_del_ejemplo():
    r = transporte(cargar(PROYECTOS / "ejemplo.yaml"))
    assert r["coste"] == pytest.approx(240)
    assert r["flujos"] == {"P1": {"C1": 20, "C5": 10}, "P2": {"C4": 15},
                           "P3": {"C2": 30, "C3": 10}}

@pytest.mark.parametrize("ruta", sorted(PROYECTOS.glob("*.yaml")), ids=lambda r: r.stem)
def test_capacidad_y_demanda(ruta):
    p = cargar(ruta)
    if p.abastecimiento is None:
        pytest.skip("sin abastecimiento")
    flujos = transporte(p)["flujos"]
    for o in p.abastecimiento.origenes:
        assert sum(flujos.get(o.id, {}).values()) <= o.capacidad + 1e-6
    for d in p.abastecimiento.destinos:
        assert sum(f.get(d.id, 0) for f in flujos.values()) >= d.demanda - 1e-6

def test_cerrar_plantas_del_ejemplo():
    r = cerrar_plantas(cargar(PROYECTOS / "ejemplo.yaml"), 2)
    assert r["coste"] == pytest.approx(270)   # dos óptimos: se cierra P1 o P2
    assert len(r["plantas_abiertas"]) == 2
    # una planta cerrada no envía nada
    assert set(r["flujos"]) <= set(r["plantas_abiertas"])

def test_cerrar_plantas_con_coste_fijo():
    r = cerrar_plantas(cargar(PROYECTOS / "ejemplo.yaml"), 2, con_coste_fijo=True)
    assert r["coste"] == pytest.approx(325)
    assert r["plantas_abiertas"] == ["P1", "P3"]

def test_localizar_planta_del_ejemplo():
    r = localizar_planta(cargar(PROYECTOS / "ejemplo.yaml"))
    assert r["coste"] == pytest.approx(440)
    assert r["candidatas"] == ["2-L", "3-S"]
    assert r["coste_fijo"] == 265