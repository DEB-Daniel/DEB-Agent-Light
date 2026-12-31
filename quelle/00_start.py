# %% md
# 0 · Start: Dein Bausatz

Willkommen bei **Agent Light**. Am Ende steht neben deinem Monitor eine kleine Lampe, deren Licht zeigt, was dein KI-Agent gerade tut: Lila blitzen heißt „Claude braucht dich“, Rot blinken heißt „Build kaputt“.

Den Code dafür gibt es schon fertig. Hier baust du die wichtigsten Teile **selbst nach** und lernst dabei, was dahintersteckt: Physik, Elektronik, Datenübertragung, Wahrnehmung, Netzwerk und KI. Das sind Themen aus dem ersten bis sechsten Semester im Studiengang **Digital Engineering (DEB)** an der Hochschule Esslingen in Göppingen.

**So funktionieren die Notebooks**

- Graue Kästen sind Code. Klick hinein und drück `Shift` + `Enter`, dann läuft er.
- Wo `# TODO` steht, bist du dran. `...` ersetzt du durch deinen Code.
- Unter jeder Aufgabe steht eine **Prüfzelle**. Grüner Haken ✓ heißt: passt. Ein ✗ sagt dir, was noch fehlt.
- Bei **Frage** schreibst du deine Antwort direkt in die Textzelle: Doppelklick drauf, schreiben, mit `Shift` + `Enter` wieder schließen.
- Kästen mit **Im Studium** zeigen, in welchem Modul von DEB das Thema drankommt.
[1]
[1] Du bist in **Stufe 1 (einfach)**: Das Gerüst steht, du füllst nur die Lücken, und die Tipps stehen offen da. Genau richtig, wenn du noch nie programmiert hast.
[2]
[2] Du bist in **Stufe 2 (normal)**: Das Gerüst steht, die Tipps sind eingeklappt. Klick auf „Tipp“, wenn du hängst.
[3]
[3] Du bist in **Stufe 3 (schwer)**: Du bekommst nur den Funktionskopf und die Beschreibung, den Rest schreibst du selbst. Tipps gibt es eingeklappt.

Du kannst jederzeit die Stufe wechseln: Die Ordner `1-einfach`, `2-normal` und `3-schwer` enthalten dieselben Notebooks.

**Wörter, die gleich oft vorkommen**

| Wort | Bedeutung |
|---|---|
| **Agent** | eine KI, die selbstständig an deinem Code arbeitet, zum Beispiel Claude Code |
| **Terminal** | das Fenster, in das du Textbefehle tippst |
| **Repo** | ein Projektordner auf GitHub, mit allen früheren Ständen |
| **Build** | der Computer baut und testet den Code. „Rot“ heißt fehlgeschlagen, „grün“ heißt alles in Ordnung |
| **CI** | GitHub macht den Build automatisch bei jeder Änderung |
| **Pull Request** | der Vorschlag, deine Änderung ins Projekt zu übernehmen |
| **Bridge** | unser Programm auf deinem PC. Es entscheidet, was die Lampe zeigt |

# %% code
import platform
import sys

from helfer import REPO, bausatz_speichern, pruefe

print("Python", platform.python_version(), "auf", platform.system())
pruefe("Python 3.11 oder neuer", sys.version_info >= (3, 11), "Installiere ein neueres Python oder nutze uv (siehe Anleitung).")
pruefe("Bridge gefunden", (REPO / "bridge" / "agent_light").is_dir(), "Öffne das Notebook aus dem geforkten Repo heraus.")

# %% md
## Python in 5 Minuten

Noch nie programmiert? Diese Zelle zeigt das Wichtigste, was du für die Notebooks brauchst. Du musst nichts davon auswendig können, schau einfach wieder hier nach. Lies sie, führ sie aus und ändere ruhig ein paar Zahlen.

# %% code
# Alles hinter # ist ein Kommentar, Python ignoriert es.

anzahl = 20                      # eine Variable: ein Name für einen Wert
farbe = "#8B2BE2"                # Text steht in Anführungszeichen
print("Der Ring hat", anzahl, "LEDs")

leds = [1, 2, 3]                 # eine Liste
print("Erste LED:", leds[0])     # gezählt wird ab 0

teile = {"board": "esp32", "leds": 20}   # ein Dictionary: Name → Wert
print("LEDs:", teile["leds"])

print("Hallo"[1:3])              # Ausschnitt aus einem Text: Zeichen 1 und 2 → al

rot = (255, 0, 0)                # ein Tupel: wie eine Liste, aber fest
for wert in rot:                 # eine Schleife: der eingerückte Teil läuft für jeden Wert
    print("Kanal:", wert)

print("2 hoch 8 =", 2 ** 8)      # ** heißt hoch

def doppelt(x):                  # eine Funktion: Eingabe x ...
    return 2 * x                 # ... und mit return die Ausgabe

print(doppelt(21))

if anzahl > 10:                  # Bedingung, der eingerückte Teil läuft nur, wenn sie stimmt
    print("Viele LEDs")
else:
    print("Wenige LEDs")

print(f"Rechnen im Text: {anzahl} LEDs mal 3 Farben = {anzahl * 3} Kanäle")

# Ein paar Kurzformen, die dir später begegnen:
print(anzahl == 20)              # == vergleicht (True oder False), ein einzelnes = weist zu
summe = 0
summe += 5                       # dasselbe wie summe = summe + 5
print("viele" if anzahl > 10 else "wenige")   # if und else in einer Zeile
print([2 * zahl for zahl in leds])            # neue Liste aus einer alten: [2, 4, 6]
plus_eins = lambda x: x + 1                   # Mini-Funktion in einer Zeile
print(plus_eins(4))

# %% md
**Einrücken ist wichtig.** Was zu einer Funktion oder einem `if` gehört, steht 4 Leerzeichen weiter rechts.

### Übung: deine erste Funktion

Schreib `halb(x)`, die die Hälfte von `x` zurückgibt. Ersetze `...` durch deinen Code und führe die Zelle aus, dann die Prüfzelle darunter.

TIPP: Fast wie `doppelt` oben, nur geteilt statt mal: `return x / 2`.

# %% code
def halb(x):
    return x / 2  # LÖSUNG
    #? return ...   # TODO

# %% code
pruefe("Hälfte von 10", halb(10) == 5)
pruefe("Hälfte von 1", halb(1) == 0.5, f"Du hast {halb(1)}. Nimm / statt //, sonst schneidet Python die Nachkommastellen ab.")

# %% md
Grüne Haken? Dann kann es losgehen. Ein rotes ✗ ist kein Drama: Es sagt dir, was noch nicht passt. Lies den Text, ändere deinen Code, führ beide Zellen nochmal aus.

## Der Bausatz ist modular

Du suchst dir aus, womit du baust. Alles passt in dasselbe gedruckte Gehäuse, die Boards stecken in austauschbaren Kassetten.

| Teil | Varianten |
|---|---|
| **Board** | `esp32` (ESP32 DevKit, 30 Pins, USB-C) · `esp32c3` (ESP32-C3, z. B. SuperMini) · `esp8266` (Wemos D1 mini) |
| **Licht** | `ring` (Grove-Ring mit 20 LEDs, Standard) · `band` (LED-Band WS2812B, so viele LEDs, wie du abschneidest) · `rgb` (eine einzelne RGB-LED auf dem Steckbrett) |
| **Gehäuse** | 3D-Druck (Sockel schwarz, Diffusor weiß) oder ohne Gehäuse |

Noch keine Hardware? Kein Problem. Alle Notebooks laufen auch ohne, und der **Simulator** zeigt dir das Licht im Browser.

Was du hier einträgst, gilt nur für die Notebooks. Die Lampe selbst stellst du später in einer einzigen Datei ein, `firmware/lampe.ini` (siehe [Hardware-Anleitung](../../docs/02_HARDWARE.md)).

## Aufgabe 1: Trag deinen Bausatz ein

Die späteren Notebooks rechnen mit deinen Teilen, zum Beispiel wie viel Strom dein Licht braucht.

# %% code
mein_bausatz = {
    "board": "esp32",      # LÖSUNG
    "licht": "ring",       # LÖSUNG
    "leds": 20,            # LÖSUNG
    "gehaeuse": True,      # LÖSUNG
    #? "board": ...,      # TODO: "esp32", "esp32c3" oder "esp8266"
    #? "licht": ...,      # TODO: "ring", "band" oder "rgb"
    #12? "leds": ...,     # TODO: Grove-Ring 20, Band so viele wie du hast, einzelne RGB-LED 1
    #3? "leds": ...,      # TODO
    #? "gehaeuse": ...,   # TODO: True oder False
}

# %% md
TIPP: Texte stehen in Anführungszeichen, `True`/`False` und Zahlen nicht. Noch nichts gekauft? Nimm den Standard: `"esp32"`, `"ring"`, `20`, `True`.

# %% code
pruefe("Board bekannt", mein_bausatz["board"] in ("esp32", "esp32c3", "esp8266"))
pruefe("Licht bekannt", mein_bausatz["licht"] in ("ring", "band", "rgb"), "Genau so geschrieben: \"ring\", \"band\" oder \"rgb\".")
leds = mein_bausatz["leds"]
if mein_bausatz["licht"] == "rgb":
    pruefe("LED-Anzahl passt zum Licht", leds == 1, "Eine einzelne RGB-LED ist genau 1.")
else:
    pruefe("LED-Anzahl passt zum Licht", isinstance(leds, int) and 1 <= leds <= 300, "Eine ganze Zahl, zum Beispiel 20 für den Grove-Ring.")
pruefe("Gehäuse ja oder nein", isinstance(mein_bausatz["gehaeuse"], bool))
bausatz_speichern(mein_bausatz)
print("Gespeichert. Die nächsten Notebooks kennen jetzt deinen Bausatz.")

# %% md
## Frage: Warum überhaupt ein Licht?

Du könntest auch einfach ins Terminal schauen. Warum ist ein Licht **neben** dem Monitor besser, wenn Claude gerade zehn Minuten an deinem Code arbeitet? Ein Satz reicht.

ANTWORT: Man muss nicht ständig nachschauen. Das Licht liegt im Augenwinkel (peripheres Sehen) und meldet sich nur, wenn etwas zu tun ist. So kann man nebenher etwas anderes machen, ohne die Frage des Agents zu verpassen.

> **Im Studium:** Wie Menschen urteilen und entscheiden, und wie man Produkte danach gestaltet, ist Thema im Modul **NutzerInnenverhalten** (5. Semester). Genau in diesem Fach ist Agent Light entstanden.

**Weiter:** [1 · Die Lichtsprache](01_lichtsprache.ipynb)
