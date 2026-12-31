# %% md
# 1 · Die Lichtsprache

Dein Agent arbeitet, wartet auf dich, ein Build läuft, ein Test ist rot: **ein einziges Licht** muss das alles zeigen. Passieren zwei Dinge gleichzeitig, braucht es eine Regel, welches wichtiger ist.

In diesem Notebook baust du genau diese Regel, die später in der echten Lampe läuft, und entwirfst einen eigenen Zustand.

**Du lernst:** Datenstrukturen, Sortieren mit eigenem Schlüssel, wie ein Computer Farben speichert und warum Lila nur für eine Sache da ist.

# %% code
from helfer import LOOKS, farbe, pruefe, zeige

# Alle Zustände, die das Licht kennt:
zeige(list(LOOKS))

# %% md
## Wie ist ein Zustand aufgebaut?

Jeder Zustand hat eine **Priorität** (höher = wichtiger), eine **Farbe**, eine **Animation**, eine **Helligkeit** und eine **Lebensdauer** (`ttl_s`, danach verschwindet er von selbst, `None` = bleibt).

# %% code
for name, look in LOOKS.items():
    print(f"{name:14} Prio {look.priority:4}  {look.color}  {look.anim:15} hell {look.brightness:.2f}  TTL {look.ttl_s}")

# %% md
## Aufgabe 1: Welcher Zustand gewinnt?

Schreib die Funktion `wichtigster`. Sie ist das Herz der Bridge (dort heißt sie `_ranked`, in `bridge/agent_light/engine.py`).

Regeln:
1. Höchste Priorität gewinnt (`LOOKS[zustand].priority`).
2. Bei gleicher Priorität gewinnt der **neuere** Eintrag (größeres `seit`).
3. Keine Einträge: `"idle"`.

TIPP: `max(liste, key=...)` nimmt das größte Element nach deinem eigenen Maßstab. Ein Tupel als Schlüssel vergleicht erst das erste Feld, bei Gleichstand das zweite: `key=lambda e: (LOOKS[e[0]].priority, e[1])`.

# %% code
def wichtigster(eintraege):
    """eintraege: Liste von (zustand, seit). Gibt den Zustand zurück, den das Licht zeigen soll."""
    if not eintraege:                                                        # LÖSUNG
        return "idle"                                                        # LÖSUNG
    zustand, _ = max(eintraege, key=lambda e: (LOOKS[e[0]].priority, e[1]))  # LÖSUNG
    return zustand                                                           # LÖSUNG
    #12? if not eintraege:
    #12?     return ...          # TODO: was zeigt das Licht, wenn nichts los ist?
    #12? zustand, seit = max(eintraege, key=lambda e: (..., ...))   # TODO: erst Priorität, dann seit
    #12? return zustand
    #3? # TODO: deine Lösung
    #3? ...

# %% code
pruefe("Leere Liste", wichtigster([]) == "idle")
pruefe("Agent wartet schlägt Build rot", wichtigster([("ci_failed", 1), ("agent_waiting", 0)]) == "agent_waiting",
       "Schau dir die Prioritäten an.")
pruefe("Build läuft schlägt Agent arbeitet", wichtigster([("agent_working", 5), ("ci_running", 1)]) == "ci_running")
pruefe("Gleiche Prio: der neuere gewinnt", wichtigster([("ci_passed", 1), ("agent_done", 2)]) == "agent_done",
       "Bei gleicher Priorität entscheidet seit.")
pruefe("… egal, was zuerst in der Liste steht", wichtigster([("agent_done", 2), ("ci_passed", 1)]) == "agent_done",
       "Vergleich seit, nicht die Reihenfolge in der Liste.")
pruefe("Alt, aber wichtiger", wichtigster([("agent_working", 100), ("ci_failed", 0)]) == "ci_failed",
       "Erst die Priorität. seit zählt nur bei Gleichstand.")

# %% md
## Frage: Warum gewinnt „Agent wartet“ sogar gegen einen roten Build?

ANTWORT: Ein wartender Agent blockiert die Arbeit komplett, bis man antwortet. Ein roter Build läuft nicht weg und ist auf GitHub ohnehin sichtbar. Wer zuerst die Frage beantwortet, verliert am wenigsten Zeit.

## Wie speichert ein Computer eine Farbe?

`#8B2BE2` sind drei Zahlen im **Hexadezimalsystem** (Basis 16, Ziffern 0–9 und A–F): Rot `8B`, Grün `2B`, Blau `E2`. Jede ist ein **Byte**, also 0 bis 255. `8B` = 8·16 + 11 = 139.

## Aufgabe 2: Hex in Zahlen

Schreib `hex_zu_rgb("#8B2BE2")`, das `(139, 43, 226)` zurückgibt.

TIPP: `int("8B", 16)` rechnet eine Hex-Zahl um. Mit `text[1:3]` holst du die Zeichen 1 und 2 aus einem Text.

# %% code
def hex_zu_rgb(text):
    return tuple(int(text[i:i + 2], 16) for i in (1, 3, 5))  # LÖSUNG
    #12? r = int(text[1:3], 16)
    #12? g = ...   # TODO
    #12? b = ...   # TODO
    #12? return (r, g, b)
    #3? ...   # TODO

# %% code
pruefe("Lila", hex_zu_rgb("#8B2BE2") == (139, 43, 226),
       f"Du hast {hex_zu_rgb('#8B2BE2')!r}. Gesucht sind drei Zahlen in runden Klammern (ein Tupel).")
pruefe("Weiß", hex_zu_rgb("#FFFFFF") == (255, 255, 255))
pruefe("Kleinbuchstaben gehen auch", hex_zu_rgb("#00e676") == (0, 230, 118))

# %% md
> **Im Studium:** Zahlendarstellung (binär, hexadezimal) und Datenstrukturen kommen in **Informatik 1** (1. Semester) dran, dort in C#. Python lernst du hier nebenbei, die Ideen sind dieselben.

## Aufgabe 3: Dein eigener Zustand

Du willst sehen, wenn jemand deinen Pull Request **reviewt** hat. Entwirf `pr_reviewed`.

Gestaltungsregeln aus unserem Projekt:
- **Lila gehört dem Agenten.** Kein anderer Zustand nutzt es. So muss niemand überlegen, was Lila heißt.
- **Unterscheidbar:** Deine Farbe muss sich deutlich von allen vorhandenen unterscheiden (Abstand im RGB-Raum mindestens 120, die Prüfzelle rechnet).
- **Blinken nur bei Handlungsbedarf.** Ein Review ist eine Info, kein Alarm: `solid`, `breathe` oder `flash_then_dim`.
- Wichtiger als „nichts los“, unwichtiger als ein laufender Build (Priorität 60).

TIPP: Probier ein helles Cyan (`#00E5FF`) oder Pink (`#FF00AA`) und schau, was die Prüfzelle sagt. Orange liegt zu nah an Gelb und Rot.

# %% code
mein_zustand = {
    "color": "#00E5FF",        # LÖSUNG
    "anim": "flash_then_dim",  # LÖSUNG
    "priority": 45,            # LÖSUNG
    #? "color": "#______",     # TODO: Farbe als Hex
    #? "anim": "______",       # TODO: solid, breathe oder flash_then_dim
    #? "priority": 0,          # TODO
}

# %% code
import math

c = mein_zustand["color"]
pruefe("Gültige Hex-Farbe", len(c) == 7 and c[0] == "#" and all(z in "0123456789abcdefABCDEF" for z in c[1:]))
abstaende = {n: math.dist(hex_zu_rgb(c), hex_zu_rgb(lk.color)) for n, lk in LOOKS.items()}
naechster = min(abstaende, key=abstaende.get)
pruefe("Kein Lila", abstaende.get("agent_waiting", 999) >= 120, "Lila ist für den Agenten reserviert.")
pruefe("Deutlich anders", abstaende[naechster] >= 120,
       f"Zu nah an {naechster} ({LOOKS[naechster].color}), Abstand {abstaende[naechster]:.0f}.")
pruefe("Leuchtet überhaupt", max(hex_zu_rgb(c)) >= 150, "Schwarz und sehr dunkle Farben kann eine LED nicht zeigen.")
pruefe("Kein Blinken", mein_zustand["anim"] in ("solid", "breathe", "flash_then_dim"))
pruefe("Priorität passt", 0 < mein_zustand["priority"] < 60)
farbe(c, f"pr_reviewed · nächste Farbe: {naechster} (Abstand {abstaende[naechster]:.0f})")

# %% md
## Geschafft

Deine Regel aus Aufgabe 1 entscheidet auch in der echten Bridge. Willst du `pr_reviewed` wirklich einbauen: in `bridge/agent_light/states.py` eintragen, in `simulator/index.html` dieselben Werte in die Tabelle `looks`, dazu Name, Erklärung und Muster in `NAMES`, `HELP` und `PATTERN`, die LED-Farbe in `firmware/src/led_colors.h`, die Bildschirmfarbe in `docs/brand/tokens.css`, den Zustand in die Liste `STATES` in `docs/farbplan/build.py` und eine Zeile in `docs/FARBPLAN.md`. Danach baut `uv run python docs/farbplan/build.py` die Bilder neu. Fast jede vergessene Stelle meldet dir `uv run pytest`, nur `STATES` und die drei Texte im Simulator musst du selbst prüfen. Dann einen eigenen Test schreiben und einen Pull Request aufmachen. So läuft Softwareentwicklung im Team, und so lernt man es in **Produktentwicklung 1** (3. Semester: GitHub, Pull Requests, Testautomatisierung).

**Weiter:** [2 · Strom und LED](02_strom_und_led.ipynb)
