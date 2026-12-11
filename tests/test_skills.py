import re
from pathlib import Path

import pytest
import yaml

SKILLS = Path(__file__).parent.parent / ".github" / "skills"
CARPETAS = sorted(c for c in SKILLS.iterdir() if c.is_dir())   # sin ficheros sueltos como .DS_Store


@pytest.mark.parametrize("carpeta", CARPETAS, ids=lambda c: c.name)
def test_skill_bien_escrita(carpeta):
    texto = (carpeta / "SKILL.md").read_text(encoding="utf-8")
    assert texto.startswith("---\n"), "SKILL.md empieza con su cabecera, entre dos líneas ---"
    cabecera = yaml.safe_load(texto.split("---\n")[1])
    assert cabecera["name"] == carpeta.name                    # lo exige el estándar de las skills
    assert re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", cabecera["name"])
    assert 0 < len(cabecera["description"]) <= 1024