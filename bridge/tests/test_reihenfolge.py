"""„Das oberste gewinnt“: README und Seiten listen die Zustände in der Reihenfolge aus states.py."""
from pathlib import Path

import pytest

from agent_light.states import LOOKS

ROOT = Path(__file__).resolve().parents[2]
ZUSTAENDE = ["agent_waiting", "ci_failed", "agent_limit", "agent_done",
             "ci_running", "agent_working", "idle", "offline"]
# So beginnt die Zeile eines Zustands in der jeweiligen Datei
ZEILEN = {
    "README.md": [f'alt="{a}' for a in ("Lila, blitzt", "Rot, blinkt", "Rot, einmal", "Grün, blitzt", "Gelb, Lauflicht",
                                           "Lila, Lauflicht", "Blau, steht", "Weiß, blinkt")],
    "docs/site/index.html": [f"['{z}'," for z in ZUSTAENDE],
    "docs/site/nfc/index.html": [
        "'Agent wartet auf dich'", "'Build kaputt'", "'Nutzungslimit erreicht'", "'Fertig'", "'Build läuft'",
        "'Agent arbeitet'", "'Ruhe'", "'Keine Verbindung'",
    ],
}


def test_zustaende_sind_nach_prioritaet_sortiert():
    prios = [LOOKS[z].priority for z in ZUSTAENDE]
    assert prios == sorted(prios, reverse=True)


@pytest.mark.parametrize("datei", ZEILEN)
def test_reihenfolge_auf_der_seite(datei):
    text = (ROOT / datei).read_text(encoding="utf-8")
    stellen = [text.index(z) for z in ZEILEN[datei]]
    assert stellen == sorted(stellen), datei
