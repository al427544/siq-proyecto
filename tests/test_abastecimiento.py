from pathlib import Path

import pytest

from siq_proyecto.abastecimiento import transporte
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