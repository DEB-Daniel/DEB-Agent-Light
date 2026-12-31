# %% md
# 5 · Licht in Bewegung

Eine LED kann nur heller oder dunkler werden. Trotzdem erkennst du sofort, ob sie **ruhig atmet** oder **hektisch blinkt**, und das löst ganz unterschiedliche Gefühle aus. Genau das nutzen wir: Bewegung heißt „läuft“, zwei kurze Blitze heißen „wartet auf dich“, gleichmäßiges Blinken heißt „Achtung“.

Eine Animation ist bei uns eine Funktion: Sie bekommt die **Phase** `p` (0 = Anfang, 1 = Ende einer Periode) und gibt einen Helligkeitsfaktor von 0 bis 1 zurück. Die Firmware ruft sie 50-mal pro Sekunde auf.

**Du lernst:** Funktionen als Bausteine, Schwingungen mit dem Kosinus und was Wahrnehmung mit Design zu tun hat.

# %% code
import math

from helfer import kurve, pruefe, vorschau


def solid(p):   # Beispiel: immer an
    return 1.0


kurve(solid, "solid")

# %% md
## Aufgabe 1: Blinken

Erste Hälfte der Periode an (1,0), zweite Hälfte gedimmt (0,15). Ganz aus machen wir die LED nie, sonst sieht es aus, als wäre die Lampe kaputt.

TIPP: `return 1.0 if p < 0.5 else ...`

# %% code
def blink(p):
    return 1.0 if p < 0.5 else 0.15  # LÖSUNG
    #? # TODO: 1.0 in der ersten Hälfte, sonst 0.15
    #? return ...

# %% code
pruefe("Anfang an", blink(0.1) == 1.0)
pruefe("Ende gedimmt", blink(0.9) == 0.15, "Zweite Hälfte: 0.15, nicht 0.")
pruefe("Wechsel genau in der Mitte", blink(0.45) == 1.0 and blink(0.55) == 0.15, "Umgeschaltet wird bei p = 0.5.")
kurve(blink, "blink", "#FFFFFF")
vorschau(blink, "#FFFFFF", 1000)

# %% md
## Aufgabe 2: Atmen ist eine Schwingung

Weiß atmet, wenn die Lampe deinen PC noch nicht gefunden hat. Atmen ist weich, ohne Sprünge, wie ein Pendel. Physikalisch ist das eine **harmonische Schwingung**, und die beschreibt der Kosinus: `0.5 - 0.5 * cos(2π·p)` läuft sanft von 0 hoch auf 1 und wieder zurück.

Bau damit `breathe`: unten 0,15, oben 1,0.

TIPP: π heißt in Python `math.pi`, also `math.cos(2 * math.pi * p)`. Erst die Schwingung von 0 bis 1 bauen, dann strecken: `0.15 + 0.85 * schwingung`.

# %% code
def breathe(p):
    return 0.15 + 0.85 * (0.5 - 0.5 * math.cos(2 * math.pi * p))  # LÖSUNG
    #12? schwingung = 0.5 - 0.5 * math.cos(...)   # TODO: 2π·p
    #12? return ...                                # TODO: auf 0.15 … 1.0 strecken
    #3? ...   # TODO

# %% code
pruefe("Startet dunkel", abs(breathe(0) - 0.15) < 0.01)
pruefe("Hell in der Mitte", abs(breathe(0.5) - 1.0) < 0.01)
pruefe("Weich wie ein Pendel", abs(breathe(0.125) - 0.274) < 0.01, "Nicht geradlinig hoch und runter: Nutze den Kosinus.")
spruenge = max(abs(breathe((i + 1) / 100) - breathe(i / 100)) for i in range(100))
pruefe("Keine Sprünge", spruenge < 0.05, "Atmen ist weich. Nutze den Kosinus.")
kurve(breathe, "breathe", "#FFFFFF")
vorschau(breathe, "#FFFFFF", 3000)

# %% md
> **Im Studium:** Harmonische Schwingungen (frei, gedämpft, erzwungen) und Wellen sind ein großer Teil von **Physik** (2. Semester). Dort ist es ein Pendel oder eine Feder, hier ein Licht. Die Mathematik ist dieselbe.

## Wahrnehmung: Wie schnell darf es sein?

- **Ruhiges Atmen** liegt bei etwa 12 bis 20 Atemzügen pro Minute, also 3 bis 5 Sekunden pro Atemzug. So langsam wirkt Licht entspannt. Unser weißes Atmen dauert 3 Sekunden. `agent_waiting` darf nicht entspannt wirken, weil jemand auf dich wartet: Es blitzt zweimal kurz und macht dann Pause.
- **Mehr als 3 Blitze in irgendeiner Sekunde** können bei Menschen mit Epilepsie Anfälle auslösen (Richtlinie WCAG 2.3.1). Darum blinkt bei uns nichts schneller.
- Rot-Grün-Schwäche haben rund 8 % der Männer. Darum unterscheiden sich unsere Zustände auch im **Muster**, nicht nur in der Farbe: Lila blitzt zweimal und macht Pause, Rot blinkt gleichmäßig, Grün leuchtet kurz auf und wird ruhig.

## Aufgabe 3: Dein Herzschlag

Entwirf eine eigene Animation `herzschlag`: **zwei kurze Schläge**, dann Pause. Bumm-bumm … bumm-bumm.

Regeln:
- Werte zwischen 0,1 und 1,0 (nie ganz aus)
- genau zwei helle Spitzen pro Periode, dicht hintereinander: Abstand höchstens 0,4. Sonst ist es keine Pause, sondern gleichmäßiges Blinken
- eine Periode von mindestens 1000 ms. Warum so viel? WCAG zählt in *jedem* Fenster von einer Sekunde. Bei deutlich kürzerer Periode passen zwei Schläge plus die beiden der nächsten Periode in eine Sekunde, das wären vier. Mit 1000 ms bleiben es sicher höchstens drei.

TIPP: Ein Schlag ist ein schmales Dreieck: `max(0, 1 - abs(p - mitte) / 0.06)`. Zwei davon mit `max()` kombinieren, bei `mitte` = 0,1 und 0,3. Die Prüfung zählt nur Spitzen, die heller als 0,8 sind.

# %% code
def herzschlag(p):
    def schlag(mitte):                                      # LÖSUNG
        return max(0.0, 1 - abs(p - mitte) / 0.06)          # LÖSUNG
    return 0.1 + 0.9 * max(schlag(0.1), schlag(0.3))        # LÖSUNG
    #12? def schlag(mitte):          # ein kurzer Puls um p = mitte
    #12?     return max(0.0, 1 - abs(p - mitte) / 0.06)
    #12? return 0.1 + 0.9 * max(..., ...)   # TODO: zwei Schläge
    #3? ...   # TODO


periode_ms = 1200  # LÖSUNG
#? periode_ms = ...  # TODO: Länge einer Periode in Millisekunden

# %% code
werte = [herzschlag(i / 400) for i in range(401)]
pruefe("Nie ganz aus", min(werte) >= 0.1 - 1e-9)
pruefe("Nicht heller als 1", max(werte) <= 1.0 + 1e-9)
spitzen = [i / 400 for i in range(400) if werte[i] > 0.8 and werte[i] >= werte[i - 1 if i else 399] and werte[i] > werte[i + 1]]
pruefe("Zwei Schläge", len(spitzen) == 2, f"Gefunden: {len(spitzen)} Spitzen über 0.8.")
abstand = spitzen[1] - spitzen[0]
pruefe("Danach eine Pause", min(abstand, 1 - abstand) <= 0.4 + 1e-9, f"Die Schläge liegen {abstand:.2f} auseinander. Rück sie enger zusammen.")
pruefe("Nicht zu schnell", periode_ms >= 1000, f"periode_ms ist {periode_ms}. Mindestens 1000, dann sind es sicher höchstens 3 Blitze in einer Sekunde.")
kurve(herzschlag, "herzschlag", "#FF1E1E")
vorschau(herzschlag, "#FF1E1E", periode_ms)

# %% md
## Frage: Für welchen Zustand würdest du den Herzschlag nehmen?

ANTWORT: Er ähnelt `agent_waiting` (zweimal kurz, dann Pause), nur weicher. Er passt also zu etwas, das dich freundlich ruft. Für einen anderen Zustand würde man die beiden leicht verwechseln, für „nichts los“ ist er zu unruhig. Eine gute Begründung zählt mehr als die Wahl.

## Vom Notebook auf die Lampe

Deine Funktionen gibt es fast 1:1 auf dem ESP. In `firmware/src/anim.h` steht `breathe` so:

```cpp
case BREATHE: return 0.15f + 0.85f * (0.5f - 0.5f * cosf(2 * PI * p));
```

Willst du `herzschlag` wirklich einbauen, brauchst du fünf Stellen:

1. `firmware/src/anim.h`: neuer Wert im `enum Anim`, in `parseAnim` und ein `case` in `level`
2. `simulator/index.html`: dieselbe Formel in der Funktion `level`, und oben in der Tabelle `looks` beim Zustand die neue `anim`
3. `protocol/schema.json`: den neuen Namen bei `anim` eintragen
4. `bridge/agent_light/states.py`: einem Zustand die Animation geben
5. `docs/farbplan/build.py`: dieselbe Formel in `level`, danach baut `uv run python docs/farbplan/build.py` die Bilder neu

Dann Pull Request aufmachen. Die CI baut die Firmware und prüft, dass Simulator und Bridge zusammenpassen.

**Weiter:** [6 · Woher weiß das Licht, was Claude tut?](06_hooks.ipynb)
