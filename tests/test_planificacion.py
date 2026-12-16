from pathlib import Path

import pytest

from siq_proyecto.modelo import cargar
from siq_proyecto.planificacion import camino_critico

PROYECTOS = Path(__file__).parent.parent / "proyectos"


def test_camino_critico_del_ejemplo():
    r = camino_critico(cargar(PROYECTOS / "ejemplo.yaml"))
    assert r["duracion"] == 38
    assert r["criticas"] == ["B", "D", "E", "F"]
    assert r["actividades"]["A"]["holgura"] == 3
    assert r["actividades"]["C"]["holgura"] == 9

@pytest.mark.parametrize("ruta", sorted(PROYECTOS.glob("*.yaml")), ids=lambda r: r.stem)
def test_precedencias(ruta):
    p = cargar(ruta)
    if not p.actividades:
        pytest.skip("sin actividades")
    r = camino_critico(p)
    a = r["actividades"]
    for act in p.actividades:
        for i in act.precedentes:
            assert a[act.id]["es"] >= a[i]["ef"]   # no empieza antes de que acabe i
        assert a[act.id]["lf"] <= r["duracion"]
    assert r["criticas"]                           # siempre hay alguna crítica