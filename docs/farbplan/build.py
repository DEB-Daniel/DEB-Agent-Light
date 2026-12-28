"""Baut die Bilder zum Farbplan (docs/FARBPLAN.md) aus der Lichtsprache.

Farben, Muster und Helligkeit kommen direkt aus bridge/agent_light/states.py, damit der Plan
nie von der Lampe abweicht. Nach einer Änderung dort neu bauen:

    uv run python docs/farbplan/build.py

Ergebnis: ein bewegter Ring pro Zustand (*.svg) und die Folie farbplan.html (16:9).
farbplan.png ist ein Standbild davon: farbplan.html?still in 1920x1080 abfotografiert.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1] / "bridge"))
from agent_light.states import LOOKS  # noqa: E402

LEDS = 20
STATES = ["agent_waiting", "ci_failed", "agent_limit", "agent_done", "ci_running", "agent_working", "idle", "offline"]


def level(anim: str, p: float, i: int) -> float:
    """Helligkeit 0..1 einer LED, gleiche Rechnung wie firmware/src/anim.h."""
    if anim == "breathe":
        return 0.15 + 0.85 * (0.5 - 0.5 * math.cos(2 * math.pi * p))
    if anim == "blink":
        return 1.0 if p < 0.5 else 0.15
    if anim == "double_flash":
        return 1.0 if p < 0.1 or 0.2 <= p < 0.3 else 0.03
    if anim == "chase":
        d = abs(i - p * LEDS)
        return max(0.15, 1 - min(d, LEDS - d) / 2)
    if anim == "flash_then_dim":          # 2 s voll, dann ruhig (hier nach 8 s von vorn)
        return 1.0 if p < 0.25 else 0.3
    if anim == "flash_once":              # 2 s voll, dann aus (hier nach 8 s von vorn)
        return 1.0 if p < 0.25 else 0.0
    return 1.0


def ring(state: str) -> str:
    """Der LED-Ring als bewegtes SVG."""
    look = LOOKS[state]
    steps = 1 if look.anim == "solid" else 40 if look.anim in ("chase", "breathe") else 50
    dur = look.period_ms * (4 if look.anim in ("flash_then_dim", "flash_once") else 1)
    mode = "linear" if look.anim in ("chase", "breathe") else "discrete"

    def values(i: int) -> list[str]:
        n = steps + (mode == "linear")    # linear: letzter Wert = erster, sonst ruckelt es
        # Bildschirm-Gamma: 30 % Licht sehen für das Auge deutlich heller aus als 30 % Deckkraft
        return [f"{max(0.03, look.brightness * level(look.anim, (k % steps) / steps, i)) ** (1 / 2.2):.2f}"
                for k in range(n)]

    def group(inner: str, i: int) -> str:
        v = values(i)
        anim = "" if steps == 1 else (f'<animate attributeName="opacity" dur="{dur}ms" repeatCount="indefinite" '
                                      f'calcMode="{mode}" values="{";".join(v)}"/>')
        return f'<g opacity="{v[0]}">{anim}{inner}</g>'

    spots = [(120 + 84 * math.sin(2 * math.pi * i / LEDS), 120 - 84 * math.cos(2 * math.pi * i / LEDS))
             for i in range(LEDS)]
    lit = [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="17" fill="{look.color}" opacity=".7" filter="url(#glow)"/>'
           f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9.5" fill="{look.color}"/>' for x, y in spots]
    light = "".join(group(s, i) for i, s in enumerate(lit)) if look.anim == "chase" else group("".join(lit), 0)
    off = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9.5"/>' for x, y in spots)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 240" width="240" height="240">'
            '<filter id="glow" x="-1" y="-1" width="3" height="3"><feGaussianBlur stdDeviation="7"/></filter>'
            '<circle cx="120" cy="120" r="84" fill="none" stroke="#000" stroke-width="50"/>'
            f'<g fill="#26242b">{off}</g>{light}</svg>\n')


# Gruppe, Helligkeit, [(Zustand, Name, Farbe und Muster, Zeitpunkt fürs Standbild in s)]
SLIDE = [
    ("Du bist dran", "100 %", [("agent_waiting", "Agent wartet", "Lila, blitzt zweimal", 0.05),
                               ("ci_failed", "Build kaputt", "Rot, blinkt", 0.1)]),
    ("Geschafft", "blitzt, dann ruhig", [("agent_done", "Fertig", "Grün, blitzt einmal", 0.5)]),
    ("Läuft noch", "25 bis 30 %", [("ci_running", "Build läuft", "Gelb, Lauflicht", 0.2),
                                   ("agent_working", "Agent arbeitet", "Lila, Lauflicht", 0.25)]),
    ("Nichts zu tun", "5 %", [("idle", "Ruhe", "Blau, steht still", 0)]),
]

PAGE = """<!doctype html>
<html lang="de"><head><meta charset="utf-8"><title>Agent Light · Farbplan</title>
<!-- Gebaut von build.py, nicht von Hand ändern. Im Browser öffnen, F11 für Vollbild. -->
<style>
@font-face{font-family:"D-DIN";src:url("../site/fonts/D-DIN.otf");font-weight:400}
@font-face{font-family:"D-DIN";src:url("../site/fonts/D-DIN-Bold.otf");font-weight:700}
@font-face{font-family:"D-DIN Condensed";src:url("../site/fonts/D-DINCondensed-Bold.otf");font-weight:700}
*{box-sizing:border-box;margin:0}
html{font-size:min(calc(100vw/192),calc(100vh/108));background:#141316}
body{width:192rem;height:108rem;margin:auto;padding:9rem 9rem 7rem;color:#f2f1f4;
  font-family:"D-DIN",Arial,sans-serif;display:flex;flex-direction:column}
h1{font:700 13rem/1 "D-DIN Condensed","Arial Narrow",Arial,sans-serif;text-transform:uppercase;letter-spacing:.02em}
main{flex:1;display:grid;grid-template-columns:2fr 1fr 2fr 1fr;column-gap:4rem;align-items:center}
section{border-top:.2rem solid #a29fae;padding-top:2rem}
h2{font-size:4.6rem;line-height:1.1;white-space:nowrap}
h2+p{font-size:3.2rem;color:#a29fae;margin-top:.6rem;white-space:nowrap}
.r{display:flex;margin-top:5rem}
figure{flex:1;min-width:0}
svg{display:block;width:26rem;height:26rem;margin-left:-1rem}
b{display:block;font-size:3.6rem;line-height:1.15;margin-top:2.4rem}
figcaption span{display:block;margin-top:.6rem;font-size:3rem;color:#a29fae}
footer{font-size:3rem;color:#a29fae}
</style></head><body>
<h1>Je heller, desto wichtiger</h1>
<main>
%s</main>
<footer>Weiß blinkt oder atmet: Die Lampe hat keine Verbindung.
 Rot leuchtet nur einmal kurz: Nutzungslimit erreicht.</footer>
<script>
// ?still oder "weniger Bewegung" im System: Standbild mit typischem Moment je Muster
if(location.search==="?still"||matchMedia("(prefers-reduced-motion:reduce)").matches)
  document.querySelectorAll("figure").forEach(f=>{
    const s=f.querySelector("svg");s.pauseAnimations();s.setCurrentTime(+f.dataset.t)});
</script></body></html>
"""


def slide() -> str:
    out = ""
    for title, bright, items in SLIDE:
        figs = "".join(f'<figure data-t="{t}">{ring(s).strip()}'
                       f'<figcaption><b>{name}</b><span>{look}</span></figcaption></figure>\n'
                       for s, name, look, t in items)
        out += f'<section><h2>{title}</h2><p>{bright}</p><div class="r">\n{figs}</div></section>\n'
    return PAGE % out


def files() -> dict[str, str]:
    return {**{f"{s}.svg": ring(s) for s in STATES}, "farbplan.html": slide()}


if __name__ == "__main__":
    for name, text in files().items():
        (HERE / name).write_text(text, encoding="utf-8", newline="\n")
        print(name)
