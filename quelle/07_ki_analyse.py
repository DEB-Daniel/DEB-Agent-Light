# %% md
# 7 · Eine KI, die Fehler erklärt

Der Build ist rot. Im Log stehen 3.000 Zeilen, irgendwo dazwischen ist der Grund. Agent Light kann das Log an eine KI schicken, die **lokal auf deinem PC** läuft (Ollama), und dir in einem Satz sagen, was kaputt ist und was du tun kannst.

Klingt nach „einfach ChatGPT fragen“. Mit einem kleinen, kostenlosen Modell klappt das aber nur, wenn man drumherum gut baut:

1. **Filtern:** aus tausenden Zeilen die wichtigen machen
2. **Regeln:** Bekanntes erkennen, bevor die KI rät
3. **Format:** die KI zwingen, maschinenlesbar zu antworten
4. **Messen:** wie gut ist das Ganze wirklich?

**Du lernst:** reguläre Ausdrücke, JSON-Schemas und wie man KI-Systeme prüft. Du brauchst **keine** KI installiert, nur der Live-Teil am Ende ist optional.

# %% code
import json
import random
import re
from pathlib import Path

from helfer import pruefe

faelle = json.loads(Path("daten/fehlerfaelle.json").read_text(encoding="utf-8"))
print(len(faelle), "nachgebaute, realistische Fehlerbilder, jeweils mit der richtigen Antwort. Ein Beispiel:\n")
print(json.dumps(faelle[0], indent=1, ensure_ascii=False))

# %% md
## Aufgabe 1: Filtern

So sieht ein echtes Log aus: Installationen, Fortschritt, Zeitstempel, und irgendwo die Zeilen, die zählen. Kleine Modelle verlieren sich in so viel Rauschen und werden langsam, weil jede Zeile Rechenzeit kostet.

Schreib `filtern`: Behalte nur Zeilen, in denen eines der Signalwörter vorkommt (Groß- und Kleinschreibung egal).

TIPP: `log.splitlines()` gibt die Zeilen, `zeile.lower()` macht alles klein, `any(s in zeile.lower() for s in SIGNALE)` prüft, ob eins vorkommt. Am Ende mit `"\n".join(...)` wieder zusammenkleben.

# %% code
random.seed(1)
rauschen = [f"Downloading package-{i}.whl ({random.randint(10, 900)} kB)" for i in range(1500)]
log = "\n".join(rauschen[:1000] + [
    "tests/test_rechner.py::test_add FAILED",
    "    def test_add():",
    ">       assert add(1, 2) == 3",
    "E       AssertionError: assert 4 == 3",
] + rauschen[1000:] + ["FAILED tests/test_rechner.py::test_add - AssertionError",
                        "Error: Process completed with exit code 1."])

print(len(log.splitlines()), "Zeilen,", len(log), "Zeichen")
SIGNALE = ["error", "failed", "assert", "traceback", "exception"]

# %% code
def filtern(log):
    return "\n".join(z for z in log.splitlines() if any(s in z.lower() for s in SIGNALE))  # LÖSUNG
    #12? behalten = []
    #12? for zeile in log.splitlines():
    #12?     if False:            # TODO: False ersetzen. Kommt ein Signalwort in zeile.lower() vor?
    #12?         behalten.append(zeile)
    #12? return "\n".join(behalten)
    #3? ...   # TODO: nur Zeilen behalten, die ein Wort aus SIGNALE enthalten

# %% code
kurz = filtern(log)
print(kurz[:1500], "\n")
pruefe("Deutlich kürzer", len(kurz.splitlines()) < 20, f"Noch {len(kurz.splitlines())} Zeilen.")
pruefe("Ursache noch drin", "assert 4 == 3" in kurz)
pruefe("Groß und klein egal", "Error: Process completed" in kurz, "Vergleich mit zeile.lower(), nicht mit zeile.")
print(f"Von {len(log)} auf {len(kurz)} Zeichen: {100 - 100 * len(kurz) / len(log):.1f} % gespart")

# %% md
Die Bridge macht dasselbe etwas schlauer: Sie behält auch ein paar Zeilen **um** jeden Treffer herum, entfernt Farbcodes und Zeitstempel und bevorzugt die letzten Treffer, weil der entscheidende Fehler meist am Ende steht.

> **Im Studium:** Daten aufbereiten, Fehlerarten erkennen und die Qualität von Daten bewerten ist Teil von **Technische Datenerfassung** (3. Semester).

## Aufgabe 2: Regeln vor der KI

Beim Test auf einem Laptop kam heraus: Ein kleines lokales Modell (`qwen2.5:7b`, hier nehmen wir das noch kleinere `qwen2.5:3b`) erkennt Testfehler gut, sagt aber fast **nie** „Paket fehlt“ (Kategorie `dependency`). Dabei ist das leicht zu erkennen: Oft verraten es feste Wendungen. Bei Python steht `No module named` im Log, npm, pip und Go schreiben etwas anderes.

Schreib einen **regulären Ausdruck**, der fehlende Pakete erkennt. Er soll mindestens 3 der 4 `dependency`-Fälle finden, aber **keinen** anderen.

Vorsicht, in regulären Ausdrücken haben manche Zeichen eine Sonderbedeutung: `.` heißt „irgendein Zeichen“, `|` heißt „oder“. Drei Punkte `...` passen also auf **jeden** Text mit drei Zeichen, und deine Regel würde alles finden.

TIPP: Mehrere Varianten verbindest du mit `|`, zum Beispiel `r"No module named|ModuleNotFoundError"`. Schau dir die Logs der dependency-Fälle an (unten ausgegeben): Welche Meldungen schreiben npm, pip und Go?

# %% code
for f in faelle:
    if f["expected"] == "dependency":
        print(f"--- {f['name']}\n{f['log'][-300:]}\n")

# %% code
PAKET_FEHLT = re.compile(r"No module named|ModuleNotFoundError|No matching distribution|"   # LÖSUNG
                         r"Could not find a version|npm ERR! code ERESOLVE|ResolutionImpossible|"  # LÖSUNG
                         r"failed to select a version|Cannot find module", re.I)            # LÖSUNG
#12? PAKET_FEHLT = re.compile(r"No module named|HIER_ERGÄNZEN", re.I)   # TODO: HIER_ERGÄNZEN durch weitere Varianten ersetzen, mit | getrennt
#3? PAKET_FEHLT = re.compile(r"HIER_ERGÄNZEN", re.I)   # TODO

# %% code
treffer = [f for f in faelle if PAKET_FEHLT.search(f["log"])]
richtig = [f for f in treffer if f["expected"] == "dependency"]
alle_dep = [f for f in faelle if f["expected"] == "dependency"]
print("Gefunden:", [f["name"] for f in treffer])
print("Alle dependency-Fälle:", [f["name"] for f in alle_dep])
pruefe("Keine Fehlalarme", len(treffer) == len(richtig), "Deine Regel findet auch Fälle, die kein Paketproblem sind.")
pruefe("Findet den Python-Fall", any(f["name"] == "import" for f in treffer))
pruefe("Mindestens 3 von 4", len(richtig) >= 3, f"Erst {len(richtig)} von {len(alle_dep)}.")

# %% md
## Frage: Warum entscheidet die Regel nicht einfach allein?

ANTWORT: Regeln kennen nur, was man ihnen beigebracht hat. Bei einem neuen Fehlerbild finden sie nichts. Darum geben die Regeln in der Bridge der KI nur einen **Hinweis** („Muster für dependency gefunden“), und die KI entscheidet. Bekannte Fehler werden so zuverlässig, unbekannte erklärt trotzdem die KI.

## Aufgabe 3: Antworten, die ein Programm versteht

Das Programm muss wissen: Testfehler, Paketproblem oder Server kaputt? Ein freier Text wie „Ich glaube, da ist ein Test kaputt“ hilft ihm nicht. Darum geben wir der KI ein **JSON-Schema** vor, also ein Formular, das sie ausfüllen muss. In Python beschreiben wir es mit `pydantic`.

# %% code
from typing import Literal

from pydantic import BaseModel, Field

Kategorie = Literal["test_failure", "build_error", "dependency", "lint", "infra", "flaky"]


class Analyse(BaseModel):
    category: Kategorie
    confidence: float = Field(ge=0, le=1)
    summary: str = Field(description="Ein Satz auf Deutsch: was ist kaputt?")
    fix_suggestion: str = Field(description="Konkreter nächster Schritt")


SCHEMA = Analyse.model_json_schema()
print(json.dumps(SCHEMA, indent=1, ensure_ascii=False)[:600], "…")

# %% md
Leider halten sich Modelle nicht immer daran. Typische Antworten:

# %% code
antworten = [
    '{"category": "test_failure", "confidence": 0.9, "summary": "add() rechnet falsch.", '
    '"fix_suggestion": "add() prüfen."}',

    'Hier ist die Analyse:\n```json\n{"category": "lint", "confidence": 0.8, "summary": "Import ungenutzt.", '
    '"fix_suggestion": "Import löschen."}\n```',

    'Der Build ist wegen eines Tippfehlers kaputt.',
]

# %% md
Schreib `auslesen`: Schneide aus dem Text den Teil vom ersten `{` bis zum letzten `}` aus und prüfe ihn mit `Analyse.model_validate_json(...)`. Gibt es keine geschweiften Klammern, wirf einen `ValueError`.

TIPP: `text.find("{")` gibt die Position der ersten Klammer, `text.rfind("}")` die der letzten (oder −1). `text[a:b + 1]` schneidet aus.

# %% code
def auslesen(text):
    start, ende = text.find("{"), text.rfind("}")                # LÖSUNG
    if start < 0 or ende < 0:                                    # LÖSUNG
        raise ValueError("keine JSON-Antwort")                   # LÖSUNG
    return Analyse.model_validate_json(text[start:ende + 1])     # LÖSUNG
    #12? start, ende = text.find("{"), text.rfind("}")
    #12? if start < 0 or ende < 0:                 # keine Klammer gefunden: kein JSON
    #12?     raise ValueError("keine JSON-Antwort")
    #12? return Analyse.model_validate_json(...)   # TODO: nur der Teil von start bis ende
    #3? ...   # TODO

# %% code
try:
    ok = auslesen(antworten[0]).category == "test_failure"
except Exception:
    ok = False
pruefe("Sauberes JSON", ok, "Schneide mit text[start:ende + 1], sonst fehlt die letzte }.")
try:
    ok = auslesen(antworten[1]).category == "lint"
except Exception:
    ok = False
pruefe("JSON mit Text drumherum", ok, "Nur den Teil zwischen { und } nehmen.")
try:
    auslesen(antworten[2])
    pruefe("Freitext erkennen", False, "Ohne JSON soll ein ValueError kommen.")
except ValueError:
    pruefe("Freitext erkennen", True)

# %% md
Und dann? Die Bridge fragt in dem Fall **einmal nach** („Deine letzte Antwort war ungültig, nur JSON!“). Klappt es wieder nicht, zeigt sie wenigstens das Ergebnis der Regeln. Ein System, das nie abstürzt, nur weil die KI Unsinn redet, ist wichtiger als eine perfekte KI.

## Aufgabe 4: Messen statt glauben

„Die KI ist ziemlich gut“ ist keine Aussage. Wie oft liegt sie richtig? Dafür gibt es die 20 Fälle mit bekannter Antwort, ein **Eval-Set**.

Hier eine Mini-KI ganz ohne KI: deine Regel von oben plus zwei fertige Regeln. Passt keine, rät sie `test_failure`. Schreib `trefferquote`: welcher Anteil der Fälle wird richtig erkannt (0 bis 1)?

TIPP: `sum(bedingung for f in faelle)` zählt, wie oft eine Bedingung wahr ist.

# %% code
REGELN = [
    ("dependency", PAKET_FEHLT),
    ("infra", re.compile(r"No space left on device|shutdown signal|Error response from daemon|toomanyrequests|"
                         r"exit code 137|out of memory|ENOSPC", re.I)),
    ("flaky", re.compile(r"passed on retry|rerun|ConnectTimeout|ReadTimeout|timed out|ETIMEDOUT|ECONNRESET", re.I)),
]


def mini_ki(log):
    for kategorie, muster in REGELN:
        if muster.search(log):
            return kategorie
    return "test_failure"

# %% code
def trefferquote(vorhersage, faelle):
    return sum(vorhersage(f["log"]) == f["expected"] for f in faelle) / len(faelle)  # LÖSUNG
    #12? richtig = sum(... for f in faelle)   # TODO: vorhersage(f["log"]) == f["expected"]
    #12? return richtig / len(faelle)
    #3? ...   # TODO: Anteil der Fälle, bei denen vorhersage(fall["log"]) == fall["expected"]

# %% code
q = trefferquote(mini_ki, faelle)
pruefe("Quote zwischen 0 und 1", 0 <= q <= 1)
probe = [{"log": "a", "expected": "lint"}, {"log": "b", "expected": "infra"}, {"log": "c", "expected": "lint"}, {"log": "d", "expected": "flaky"}]
pruefe("Richtig gezählt", trefferquote(lambda log: "lint", probe) == 0.5, "Bei 2 richtigen von 4 Fällen muss 0.5 rauskommen.")
print(f"Mini-KI nur mit Regeln: {q:.0%}\n")
for f in faelle:
    tipp = mini_ki(f["log"])
    print(f"{'richtig' if tipp == f['expected'] else 'falsch ':7} {f['name']:<13} erwartet {f['expected']:<13} Regel sagt {tipp}")

# %% md
Jetzt siehst du, wo Regeln versagen (Build-Fehler, Lint …). Genau dort muss die echte KI ran.

## Frage: Wann ist eine Trefferquote gut genug?

TIPP: Was kostet ein falscher Hinweis, was kostet gar keiner?

ANTWORT: Hängt davon ab, was ein Fehler kostet. Ein falscher Hinweis schickt einen in die falsche Richtung, kein Hinweis kostet nur etwas Zeit. Darum zeigt man lieber bei unsicheren Fällen nichts oder sagt „unsicher“ (dafür gibt es `confidence`). Außerdem: 20 Fälle sind wenig, ein Fall macht schon 5 % aus. Und wer seine Regeln so lange an denselben 20 Fällen dreht, bis alles passt, misst am Ende nur noch, wie gut er diese 20 auswendig kennt (Überanpassung, englisch *Overfitting*). Für eine belastbare Aussage braucht man neue Fälle, die beim Bauen niemand gesehen hat.

> **Im Studium:** Klassifikation, Anomalie-Erkennung und die Erklärbarkeit von KI sind Thema in **KI & Data Analytics 1** (5. Semester). Wie man KI-Systeme testet, überwacht und ihre Entscheidungen nachvollziehbar macht, vertieft **KI-Systeme** (6. Semester). Und warum 20 Fälle wenig sind, rechnet man in **Statistik** (3. Semester) nach.

## Live (optional): deine KI fragen

Hast du [Ollama](https://ollama.com) installiert und `ollama pull qwen2.5:3b` ausgeführt? Dann analysiert diese Zelle drei Fälle echt, ganz lokal. Ohne Ollama passiert nichts Schlimmes.

# %% code
import os
import urllib.error
import urllib.request

MODELL = os.environ.get("OLLAMA_MODEL", "qwen2.5:3b")


def frag_die_ki(log):
    anfrage = {
        "model": MODELL, "stream": False, "format": SCHEMA,
        "messages": [
            {"role": "system", "content": "Du analysierst fehlgeschlagene Builds. Antworte nur mit JSON, Texte auf Deutsch."},
            {"role": "user", "content": filtern(log) or log[-2000:]},
        ],
    }
    req = urllib.request.Request("http://localhost:11434/api/chat", data=json.dumps(anfrage).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as antwort:
        return auslesen(json.loads(antwort.read())["message"]["content"])


try:
    for f in faelle[:3]:
        a = frag_die_ki(f["log"])
        print(f"{f['name']}: {a.category} ({a.confidence:.0%}), erwartet {f['expected']}\n  {a.summary}\n  Tipp: {a.fix_suggestion}\n")
except (ConnectionError, TimeoutError, urllib.error.URLError):
    print(f"Ollama läuft nicht oder das Modell fehlt (ollama pull {MODELL}). Überspringe den Live-Teil.")

# %% md
## Geschafft

Du hast gerade gebaut, was in Firmen „KI-Feature“ heißt: Daten vorbereiten, Regeln und Modell kombinieren, Ausgabe absichern, Qualität messen. Das Modell selbst ist dabei der kleinste Teil.

**Weiter:** [8 · Dein Projekt](08_dein_projekt.ipynb)
