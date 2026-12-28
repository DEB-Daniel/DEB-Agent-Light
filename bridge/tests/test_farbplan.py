"""Der Farbplan (docs/FARBPLAN.md) zeigt dieselben Farben wie Simulator und Lampe."""
import importlib.util
import re
from pathlib import Path

from agent_light.states import LOOKS

ROOT = Path(__file__).resolve().parents[2]
PLAN = ROOT / "docs/farbplan"
LED_H = (ROOT / "firmware/src/led_colors.h").read_text(encoding="utf-8")
LED = dict(re.findall(r'\{"(\w+)",\s*0x([0-9A-F]{6})\}', LED_H))


def test_bilder_sind_aktuell():
    spec = importlib.util.spec_from_file_location("farbplan_build", PLAN / "build.py")
    build = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(build)
    for name, text in build.files().items():
        assert (PLAN / name).read_text(encoding="utf-8") == text, f"{name}: docs/farbplan/build.py ausführen"


def test_tabelle_passt_zu_lampe_und_simulator():
    assert set(LED) == set(LOOKS)
    zeilen = (ROOT / "docs/FARBPLAN.md").read_text(encoding="utf-8").splitlines()
    for name, look in LOOKS.items():
        if name == "agent_limit":   # steht absichtlich nicht im Plan
            continue
        bild = "agent_done" if name == "ci_passed" else name   # beide Grün, eine Zeile
        zeile = next(z for z in zeilen if f"farbplan/{bild}.svg" in z)
        for wert in (look.color, f"#{LED[name]}", f"{look.brightness * 100:.0f} %"):
            assert wert in zeile, (name, wert)
