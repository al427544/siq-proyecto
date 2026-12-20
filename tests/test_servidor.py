import asyncio
import json
import shutil
from pathlib import Path

import pytest

from siq_proyecto import contexto, servidor

EJEMPLO = Path(__file__).parent.parent / "proyectos" / "ejemplo.yaml"


@pytest.fixture(autouse=True)
def base(tmp_path, monkeypatch):
    """Cada test trabaja en una carpeta temporal, con una copia del ejemplo y sin proyecto activo."""
    (tmp_path / "proyectos").mkdir()
    shutil.copy(EJEMPLO, tmp_path / "proyectos")
    monkeypatch.setattr(contexto, "BASE", tmp_path)
    monkeypatch.setattr(contexto, "ACTIVO", None)
    monkeypatch.setattr(contexto, "RUTA", None)
    return tmp_path

def llamar(nombre, args=None):
    """Llama a una herramienta como lo haría el asistente y devuelve su respuesta."""
    r = asyncio.run(servidor.mcp.call_tool(nombre, args or {}))
    assert not r.is_error
    return json.loads(r.content[0].text)

def test_herramientas_registradas():
    tools = {t.name: t for t in asyncio.run(servidor.mcp.list_tools())}
    assert set(tools) == {"cargar_proyecto", "ver_proyecto",
                          "validar_proyecto", "modificar_actividad",
                          "transporte", "camino_critico", "cerrar_plantas", "localizar_planta"}
    assert tools["cargar_proyecto"].input_schema["required"] == ["nombre"]


def test_una_herramienta_por_fichero():
    carpeta = Path(servidor.__file__).parent / "herramientas"
    ficheros = {f.stem for f in carpeta.glob("*.py") if f.stem != "__init__"}
    assert {t.name for t in asyncio.run(servidor.mcp.list_tools())} == ficheros

def test_cargar_ver_y_validar_el_ejemplo():
    assert llamar("cargar_proyecto", {"nombre": "ejemplo"})["creado"] is False
    assert len(llamar("ver_proyecto")["proyecto"]["actividades"]) == 6
    assert llamar("validar_proyecto")["valido"] is True

def test_crear_y_modificar(base):
    assert llamar("cargar_proyecto", {"nombre": "nuevo"})["creado"] is True
    llamar("modificar_actividad", {"id": "A", "duracion": 3, "nombre": "Diseñar"})
    llamar("modificar_actividad", {"id": "B", "duracion": 4, "precedentes": ["A"]})
    llamar("modificar_actividad", {"id": "B", "coste": 10})    # solo cambia el coste
    b = llamar("ver_proyecto")["proyecto"]["actividades"][1]
    assert (b["duracion"], b["precedentes"], b["coste"]) == (4, ["A"], 10)
    texto = (base / "proyectos" / "nuevo.yaml").read_text(encoding="utf-8")
    assert "nombre: Diseñar" in texto and "coste: 10" in texto

def test_un_cambio_invalido_no_guarda_nada(base):
    llamar("cargar_proyecto", {"nombre": "nuevo"})
    llamar("modificar_actividad", {"id": "A", "duracion": 3})
    llamar("modificar_actividad", {"id": "B", "duracion": 4, "precedentes": ["A"]})
    fichero = base / "proyectos" / "nuevo.yaml"
    antes = fichero.read_text(encoding="utf-8")
    for args in ({"id": "C", "duracion": 1, "precedentes": ["X"]},   # precedente que no existe
                 {"id": "A", "precedentes": ["B"]},                  # ciclo
                 {"id": "D"}):                                       # nueva, sin duración
        assert "error" in llamar("modificar_actividad", args)
        assert fichero.read_text(encoding="utf-8") == antes
    assert len(contexto.ACTIVO.actividades) == 2

def test_sin_proyecto_cargado():
    for nombre, args in [("ver_proyecto", {}), ("validar_proyecto", {}),
                         ("modificar_actividad", {"id": "A", "duracion": 1}),
                         ("transporte", {}), ("camino_critico", {}),
                         ("cerrar_plantas", {"n_plantas": 2}), ("localizar_planta", {})]:
        assert "No hay proyecto cargado" in llamar(nombre, args)["error"]


@pytest.mark.parametrize("nombre", ["../x", "a/b", "..", "a.b", ""])
def test_nombre_no_valido(nombre):
    assert "error" in llamar("cargar_proyecto", {"nombre": nombre})
    assert contexto.ACTIVO is None

def test_transporte():
    llamar("cargar_proyecto", {"nombre": "ejemplo"})
    r = llamar("transporte")
    assert r["coste"] == 240
    assert r["resumen"].startswith("Coste mínimo de transporte: 240 u.m.")

def test_transporte_con_errores():
    llamar("cargar_proyecto", {"nombre": "nuevo"})                 # vacío: sin abastecimiento
    assert "abastecimiento" in llamar("transporte")["error"]
    llamar("cargar_proyecto", {"nombre": "ejemplo"})
    contexto.ACTIVO.abastecimiento.destinos[0].demanda = 10_000    # más de lo que se produce
    assert llamar("transporte")["error"] == "El proyecto no es válido"

def test_camino_critico():
    llamar("cargar_proyecto", {"nombre": "ejemplo"})
    r = llamar("camino_critico")
    assert r["duracion"] == 38
    assert r["criticas"] == ["B", "D", "E", "F"]
    llamar("modificar_actividad", {"id": "A", "duracion": 10})   # A pasa a ser crítica
    assert llamar("camino_critico")["duracion"] == 39

def test_cerrar_plantas():
    llamar("cargar_proyecto", {"nombre": "ejemplo"})
    assert llamar("cerrar_plantas", {"n_plantas": 2})["coste"] == 270
    r = llamar("cerrar_plantas", {"n_plantas": 2, "con_coste_fijo": True})
    assert r["plantas_abiertas"] == ["P1", "P3"]
    assert "entre 1 y 3" in llamar("cerrar_plantas", {"n_plantas": 9})["error"]
    assert "no se cubre" in llamar("cerrar_plantas", {"n_plantas": 1})["error"]


def test_localizar_planta():
    llamar("cargar_proyecto", {"nombre": "ejemplo"})
    assert llamar("localizar_planta")["candidatas"] == ["2-L", "3-S"]
    llamar("cargar_proyecto", {"nombre": "nuevo"})       # vacío: sin candidatas
    assert "candidatas" in llamar("localizar_planta")["error"]