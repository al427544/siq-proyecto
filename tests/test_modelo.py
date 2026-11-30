from pathlib import Path
from siq_proyecto.modelo import cargar, guardar

EJEMPLO = Path(__file__).parent.parent / "proyectos" / "ejemplo.yaml"

def test_carga_el_ejemplo():
    p = cargar(EJEMPLO)
    assert len(p.actividades) == 6
    assert p.actividades[2].precedentes == ["A", "B"]

def test_guardar_y_volver_a_cargar(tmp_path):
    p = cargar(EJEMPLO)
    guardar(p, tmp_path / "copia.yaml")
    assert cargar(tmp_path / "copia.yaml") == p