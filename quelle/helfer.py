"""Kleine Helfer für die Notebooks: anzeigen, zeichnen und Aufgaben prüfen.

Du musst hier nichts ändern. Neugierig reinschauen ist aber ausdrücklich erlaubt.
"""
from __future__ import annotations

import json
import sys
import uuid
from pathlib import Path

HIER = Path(__file__).resolve().parent

# Die Bridge liegt im Hauptordner des Repos. Wir suchen sie von hier aus nach oben,
# damit "import agent_light" aus jedem Notebook-Ordner heraus klappt.
for _ordner in [HIER, *HIER.parents]:
    if (_ordner / "bridge" / "agent_light").is_dir():
        sys.path.insert(0, str(_ordner / "bridge"))
        REPO = _ordner
        break
else:
    REPO = HIER

from agent_light.states import LOOKS  # noqa: E402

HG = "#141316"     # Hintergrund wie auf allen Agent-Light-Seiten
LINIE = "#3a3740"
TEXT = "#d9d6de"
LILA = "#8B2BE2"   # gehört dem Agenten, sonst niemandem


def _html(code: str) -> bool:
    try:
        from IPython.display import HTML, display
    except ImportError:
        return False
    display(HTML(code))
    return True


def pruefe(name: str, bedingung: bool, tipp: str = "") -> None:
    """Grüner Haken, wenn es passt. Sonst ein Fehler mit Tipp."""
    if bedingung:
        print(f"✓ {name}")
    else:
        tipp = tipp or "Steht in der Zelle darüber noch ... oder TODO? Erst diese Zelle ausführen, dann die Prüfzelle."
        raise AssertionError(f"✗ {name}. {tipp}")


def zeige(states: list[str]) -> None:
    """Zeigt Zustände als farbige Punkte."""
    punkte = "".join(
        f'<span style="display:inline-flex;align-items:center;gap:6px;margin:4px 14px 4px 0">'
        f'<span style="width:16px;height:16px;border-radius:50%;background:{LOOKS[s].color};'
        f'opacity:{max(.25, LOOKS[s].brightness)}"></span><code>{s}</code></span>' for s in states)
    if not _html(punkte):
        print(", ".join(states))


def farbe(hex_farbe: str, text: str = "") -> None:
    """Ein leuchtender Punkt in der Farbe hex_farbe."""
    _html(f'<div style="display:inline-flex;align-items:center;gap:12px;background:{HG};padding:12px 16px;'
          f'border-radius:10px"><div style="width:40px;height:40px;border-radius:50%;background:{hex_farbe};'
          f'box-shadow:0 0 22px {hex_farbe}"></div><span style="color:{TEXT};font-family:sans-serif">'
          f'{text}</span></div>')


def kurve(fn, titel: str = "", farbe: str = LILA, schritte: int = 200, von: float = 0, bis: float = 1,
          ymax: float = 1.0) -> None:
    """Zeichnet fn(x) für x von 'von' bis 'bis' als kleines Diagramm."""
    w, h = 440, 130
    xs = [von + (bis - von) * i / schritte for i in range(schritte + 1)]
    werte = [max(0.0, min(ymax, float(fn(x)))) / ymax for x in xs]
    pts = " ".join(f"{8 + i * (w - 16) / schritte:.1f},{h - 10 - v * (h - 26):.1f}" for i, v in enumerate(werte))
    svg = (f'<svg width="{w}" height="{h}" style="background:{HG};border-radius:10px">'
           f'<line x1="8" y1="{h - 10}" x2="{w - 8}" y2="{h - 10}" stroke="{LINIE}"/>'
           f'<polyline points="{pts}" fill="none" stroke="{farbe}" stroke-width="2.5"/>'
           f'<text x="10" y="16" fill="{TEXT}" font-size="12" font-family="monospace">{titel}</text></svg>')
    if not _html(svg):
        print(titel, " ".join(f"{v:.2f}" for v in werte[::20]))


def vorschau(fn, farbe: str = LILA, periode_ms: int = 1500, schritte: int = 40) -> None:
    """Eine LED, die fn(p) als Animation abspielt (läuft im Browser weiter, ohne Python)."""
    name = "a" + uuid.uuid4().hex[:8]
    frames = " ".join(f"{100 * i / schritte:.1f}% {{opacity:{max(0.03, min(1.0, float(fn(i / schritte)))):.3f}}}"
                      for i in range(schritte + 1))
    _html(f"<style>@keyframes {name} {{{frames}}}</style>"
          f'<div style="background:{HG};padding:18px;border-radius:10px;display:inline-block">'
          f'<div style="width:56px;height:56px;border-radius:50%;background:{farbe};'
          f'box-shadow:0 0 28px {farbe};animation:{name} {max(1, int(periode_ms))}ms linear infinite"></div></div>')


def signal(stufen: list[tuple[int, float]], titel: str = "", einheit: str = "µs", farbe: str = LILA) -> None:
    """Zeichnet ein digitales Signal: Liste aus (pegel 0/1, dauer)."""
    gesamt = sum(d for _, d in stufen) or 1
    w, h, oben, unten = 640, 110, 30, 80
    x, pts, marken = 10.0, [], []
    for pegel, dauer in stufen:
        y = oben if pegel else unten
        x2 = x + (w - 20) * dauer / gesamt
        pts += [f"{x:.1f},{y}", f"{x2:.1f},{y}"]
        x = x2
    t, x = 0.0, 10.0
    for _, dauer in stufen:
        t += dauer
        x += (w - 20) * dauer / gesamt
        marken.append(f'<line x1="{x:.1f}" y1="{unten + 4}" x2="{x:.1f}" y2="{unten + 9}" stroke="{LINIE}"/>')
    svg = (f'<svg width="{w}" height="{h}" style="background:{HG};border-radius:10px">'
           f'<text x="10" y="18" fill="{TEXT}" font-size="12" font-family="monospace">{titel}</text>'
           f'<polyline points="{" ".join(pts)}" fill="none" stroke="{farbe}" stroke-width="2"/>{"".join(marken)}'
           f'<text x="{w - 10}" y="{h - 6}" text-anchor="end" fill="{TEXT}" font-size="11" '
           f'font-family="monospace">{gesamt:g} {einheit}</text></svg>')
    if not _html(svg):
        print(titel, "".join(("‾" if p else "_") * max(1, round(d * 4)) for p, d in stufen))


BAUSATZ = HIER / "mein_bausatz.json"


def bausatz_speichern(daten: dict) -> None:
    BAUSATZ.write_text(json.dumps(daten, indent=2, ensure_ascii=False), encoding="utf-8")


def bausatz() -> dict:
    """Dein Bausatz aus Notebook 0. Ohne Datei: der Standard-Bausatz."""
    if BAUSATZ.exists():
        return json.loads(BAUSATZ.read_text(encoding="utf-8"))
    return {"board": "esp32", "licht": "ring", "leds": 20, "gehaeuse": True}


def _freundliche_fehler() -> None:
    """Macht typische Fehler bei offenen TODOs verständlich, statt einen langen Traceback zu zeigen."""
    try:
        ip = get_ipython()  # type: ignore[name-defined]  # noqa: F821
    except NameError:
        return

    def handler(shell, etype, wert, tb, tb_offset=None):
        text = str(wert)
        if etype is AssertionError and text.startswith("✗"):
            print(text)
            return None
        if etype is NameError:
            name = getattr(wert, "name", None) or text
            print(f"✗ Python kennt {name} noch nicht. Hast du die Zelle darüber schon ausgeführt (Shift + Enter)? "
                  "Oder steckt ein Tippfehler drin? Groß- und Kleinschreibung zählt.")
            return None
        if "instances of 'str'" in text or "instances of 'int' and 'str'" in text:
            print("✗ Hier steht eine Zahl in Anführungszeichen. Zahlen ohne \"…\" schreiben, also 30 statt \"30\".\n"
                  f"  Python sagt: {etype.__name__}: {text}")
            return None
        if any(w in text for w in ("NoneType", "ellipsis", "Ellipsis")):
            print("✗ Hier ist noch ein TODO offen: Eine Funktion oder Variable liefert noch nichts (None oder ...).\n"
                  f"  Python sagt: {etype.__name__}: {text}")
            return None
        return shell.showtraceback((etype, wert, tb), tb_offset=tb_offset)

    ip.set_custom_exc((AssertionError, TypeError, AttributeError, ValueError, NameError), handler)


_freundliche_fehler()
