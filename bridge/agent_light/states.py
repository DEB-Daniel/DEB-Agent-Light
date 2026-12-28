"""Lichtsprache: jeder Zustand hat Priorität, Farbe, Animation und Lebensdauer.

Gestaltungsregeln (Fach NutzerInnenverhalten):
- Lila ist exklusiv für "Agent braucht dich" bzw. "Agent arbeitet".
- Bewegung = läuft, ruhiges Licht = Ergebnis, Blinken nur bei Handlungsbedarf.
- Muster unterscheiden sich nicht nur in der Farbe (Rot-Grün-Schwäche).
- Helligkeit: Handlungsbedarf 100 %, Ergebnis blitzt voll und wird dann ruhig,
  Arbeit läuft gedimmt, Leerlauf fast aus.
- Fertig (kurz) steht über laufender Arbeit, sonst sähe man es bei mehreren Agenten nie.
- Nutzungslimit erreicht: dunkles, ruhiges Rot, bis es wieder frei ist. Du kannst nichts tun, also ruft sie nicht.
- Nichts leuchtet ewig: Auch ein abgeschossenes Terminal oder ein alter roter Build läuft ab.
- Die Farben hier sind Bildschirmfarben. Die LED nimmt eigene, reine Farben (firmware/src/led_colors.h).
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Look:
    priority: int
    color: str
    anim: str
    period_ms: int
    brightness: float
    ttl_s: float | None  # None = bleibt bis zum nächsten Event
    kind: str            # "agent" oder "ci"
    sound: str = "none"


LILA = "#8B2BE2"

LOOKS: dict[str, Look] = {
    "agent_waiting": Look(100, LILA, "double_flash", 1500, 1.0, 7200, "agent", "chirp"),
    "ci_failed":     Look(90, "#FF1E1E", "blink", 1000, 1.0, 900, "ci", "alarm"),
    "agent_limit":   Look(80, "#FF1E1E", "solid", 1000, 0.2, 18000, "agent"),
    "ci_running":    Look(60, "#FFB000", "chase", 1600, 0.3, 3600, "ci"),
    "agent_working": Look(50, LILA, "chase", 2000, 0.25, 1800, "agent"),
    "agent_done":    Look(70, "#00E676", "flash_then_dim", 2000, 1.0, 8, "agent"),
    "ci_passed":     Look(70, "#00E676", "flash_then_dim", 2000, 1.0, 20, "ci"),
    "idle":          Look(0, "#2F6FD6", "solid", 1000, 0.05, None, "none"),
    "offline":       Look(-1, "#FFFFFF", "blink", 5000, 0.3, None, "none"),
}


def light_dict(state: str) -> dict:
    lk = LOOKS[state]
    return {"state": state, "color": lk.color, "anim": lk.anim,
            "period_ms": lk.period_ms, "brightness": lk.brightness}
