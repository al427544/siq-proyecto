from pathlib import Path
from siq_proyecto.modelo import Actividad, Proyecto, cargar, guardar, validar

EJEMPLO = Path(__file__).parent.parent / "proyectos" / "ejemplo.yaml"

def test_carga_el_ejemplo():
    p = cargar(EJEMPLO)
    assert len(p.actividades) == 6
    assert p.actividades[2].precedentes == ["A", "B"]

def test_guardar_y_volver_a_cargar(tmp_path):
    p = cargar(EJEMPLO)
    guardar(p, tmp_path / "copia.yaml")
    assert cargar(tmp_path / "copia.yaml") == p

def proyecto(*actividades):
    return Proyecto(nombre="prueba", actividades=list(actividades))

def test_el_ejemplo_no_tiene_errores():
    assert validar(cargar(EJEMPLO)) == []

def test_actividad_repetida():
    p = proyecto(Actividad(id="A", duracion=1), Actividad(id="A", duracion=2))
    assert validar(p) == ["Actividad repetida: A"]

def test_precedente_que_no_existe():
    p = proyecto(Actividad(id="A", duracion=1, precedentes=["Z"]))
    assert validar(p) == ["A: el precedente Z no existe"]

def test_ciclo():
    p = proyecto(
        Actividad(id="A", duracion=1, precedentes=["B"]),
        Actividad(id="B", duracion=1, precedentes=["A"]),
    )
    errores = validar(p)
    assert errores[0].startswith("Ciclo")

def test_reduccion_mayor_que_la_duracion():
    p = proyecto(Actividad(id="A", duracion=3, reduccion_max=5))
    assert validar(p) == ["A: reduccion_max mayor que la duración"]

def test_capacidad_que_no_cubre_la_demanda():
    p = cargar(EJEMPLO)
    p.abastecimiento.destinos[0].demanda = 10_000
    assert validar(p) == [
        "La capacidad total de los orígenes y candidatos no cubre la demanda"
    ]

def test_falta_un_coste_de_transporte():
    p = cargar(EJEMPLO)
    origen = p.abastecimiento.origenes[0].id
    destino = p.abastecimiento.destinos[0].id
    del p.abastecimiento.coste_transporte[origen][destino]
    assert validar(p) == [f"Falta el coste de transporte {origen} -> {destino}"]