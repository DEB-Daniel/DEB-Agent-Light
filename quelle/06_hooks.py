# %% md
# 6 · Woher weiß das Licht, was Claude tut?

Claude Code arbeitet in deinem Terminal, das Licht steht daneben auf dem Tisch. Dazwischen gibt es **Hooks**: An bestimmten Momenten (Werkzeug starten, Erlaubnis fragen, fertig) schickt Claude Code eine kleine Nachricht an eine Adresse, die du festlegst. Bei uns ist das die **Bridge**, ein kleines Programm auf deinem PC.

Stell es dir wie eine Türklingel vor: Claude drückt, die Bridge hört es und entscheidet, welche Farbe das Licht bekommt.

**Du lernst:** JSON lesen, Ereignisse in Zustände übersetzen (ein kleiner Zustandsautomat), und was eine HTTP-Anfrage ist.

# %% code
import json

from helfer import LOOKS, pruefe, zeige

# So sieht eine echte Hook-Nachricht aus (gekürzt). Claude Code gibt sie an einen kleinen curl-Befehl,
# der sie als JSON per HTTP POST an die Bridge schickt.
nachricht = {
    "hook_event_name": "PermissionRequest",
    "session_id": "3f9a1c2e-7b4d-4e1a-9c0f-2d8e6b5a1f00",
    "cwd": "C:/Users/linus/projekte/wetter-bot",
    "tool_name": "Bash",
    "tool_input": {"command": "pytest"},
}
print(json.dumps(nachricht, indent=2, ensure_ascii=False))

# %% md
Was du da siehst, ist **JSON**: Text in einer festen Form aus Namen und Werten, fast wie ein Dictionary in Python. So können sich Programme in verschiedenen Sprachen verstehen.

Verschickt wird es mit einer **HTTP-Anfrage**, derselben Technik, mit der dein Browser eine Webseite holt. Mit `GET` fragt man etwas ab, mit `POST` schickt man Daten mit. Zurück kommt eine Zahl, der Statuscode: 200 heißt „angekommen“. Die Adresse `127.0.0.1` ist immer dein eigener PC, die Nachricht geht also nicht ins Internet.

Drei Felder brauchen wir:

| Feld | Bedeutung |
|---|---|
| `hook_event_name` | **Was** passiert gerade? |
| `session_id` | **Welches** Claude-Fenster? Brauchen wir erst in Notebook 8. |
| `cwd` | In welchem Ordner, also welches Projekt |

## Aufgabe 1: Ereignis → Zustand

Ein Arbeitsablauf mit Claude sieht meist so aus:

`UserPromptSubmit` (du schickst eine Nachricht) → `PreToolUse` → `PostToolUse` → … → `PermissionRequest` (Claude fragt dich) → `PostToolUse` → … → `Stop` (fertig) → `SessionEnd` (Fenster zu)

Dazu kommt `StopFailure`: Claude ist mit einem Fehler abgebrochen. Überleg, was du als Mensch dann tun musst.

Fülle die Tabelle. Mögliche Werte: `"agent_working"`, `"agent_waiting"`, `"agent_done"` oder `None` (Fenster ist zu, der Agent verschwindet aus dem Licht).

TIPP: Bei `StopFailure` ist Claude nicht fertig, sondern steht und braucht dich. Welcher Zustand heißt „braucht dich“?

# %% code
TABELLE = {
    "UserPromptSubmit": "agent_working",
    "PreToolUse": "agent_working",
    "PostToolUse": "agent_working",
    "PermissionRequest": "agent_waiting",  # LÖSUNG
    "Stop": "agent_done",                  # LÖSUNG
    "StopFailure": "agent_waiting",        # LÖSUNG
    "SessionEnd": None,                    # LÖSUNG
    #12? "PermissionRequest": ...,   # TODO
    #12? "Stop": ...,                # TODO
    #12? "StopFailure": ...,         # TODO
    #12? "SessionEnd": ...,          # TODO
    #3? # TODO: PermissionRequest, Stop, StopFailure, SessionEnd
}


def zustand(nachricht):
    """Gibt (zustand, bekannt) zurück. Unbekannte Ereignisse ignorieren wir."""
    ev = nachricht.get("hook_event_name", "")
    if ev in TABELLE:
        return TABELLE[ev], True
    return None, False

# %% code
from agent_light.sources import claude_hooks   # so macht es die echte Bridge

for ev in ["PermissionRequest", "Stop", "StopFailure", "SessionEnd", "PreToolUse"]:
    n = {"hook_event_name": ev}
    pruefe(ev, zustand(n) == claude_hooks.to_state(n), f"Überleg noch mal bei {ev}: Was soll der Mensch jetzt tun?")
pruefe("Unbekanntes ignorieren", zustand({"hook_event_name": "Quatsch"}) == (None, False))
zeige(["agent_working", "agent_waiting", "agent_done"])

# %% md
Was du gerade gebaut hast, ist ein **Zustandsautomat**: Ein Ereignis kommt rein, der Automat springt in einen neuen Zustand. Solche Automaten zeichnet man als Kreise mit Pfeilen, und man findet sie überall, von der Ampel bis zum Getränkeautomaten.

> **Im Studium:** Zustandsdiagramme und ihre Umsetzung als Schaltwerk kommen in **Elektronik** (3. Semester). Datenformate wie JSON und Protokolle wie HTTP, REST und MQTT sind Thema in **Technische Informatik** (3. Semester).

## Aufgabe 2: Nicht jede Benachrichtigung ist wichtig

Es gibt noch das Ereignis `Notification` mit dem Feld `notification_type`:

- `permission_prompt`: Claude braucht deine Erlaubnis
- `idle_prompt`: kommt etwa **60 Sekunden nach** `Stop`, wenn du nichts tippst

Würden wir bei `idle_prompt` lila blitzen, stünde das Licht fast immer auf „braucht dich“. Dann gewöhnt man sich daran und schaut nicht mehr hin. Das nennt man **Alarmmüdigkeit**. Ein Signal ist nur so gut, wie es selten ist.

Schreib `benachrichtigung`: bei `permission_prompt` wartet der Agent, alles andere ignorieren.

TIPP: „Ignorieren“ heißt wie in `zustand` oben: `return None, False`.

# %% code
def benachrichtigung(nachricht):
    if nachricht.get("notification_type") == "permission_prompt":  # LÖSUNG
        return "agent_waiting", True                                # LÖSUNG
    return None, False                                              # LÖSUNG
    #12? if nachricht.get("notification_type") == ...:   # TODO
    #12?     return "agent_waiting", True
    #12? return ...                                       # TODO: ignorieren
    #3? ...   # TODO: ("agent_waiting", True) bei permission_prompt, sonst (None, False)

# %% code
n = lambda t: {"hook_event_name": "Notification", "notification_type": t}  # noqa: E731
pruefe("Erlaubnis = lila", benachrichtigung(n("permission_prompt")) == ("agent_waiting", True))
pruefe("idle_prompt ignorieren", benachrichtigung(n("idle_prompt")) == (None, False),
       "Sonst blitzt das Licht dauerhaft lila.")
pruefe("passt zur Bridge", benachrichtigung(n("idle_prompt")) == claude_hooks.to_state(n("idle_prompt")))

# %% md
## Ein Agent, ein Licht

Deine Lampe zeigt im Moment **einen** Agenten: Egal aus welchem Claude-Fenster eine Meldung kommt, sie landet bei derselben Quelle `agent:claude`. Mit einem Fenster ist das genau richtig. Hast du zwei offen, überschreibt das eine das andere: Fragt Fenster B nach einer Erlaubnis und Fenster A arbeitet danach weiter, hört das Lila auf zu blitzen, obwohl B noch wartet.

Wie man das löst, ist deine Abschlussaufgabe in Notebook 8. Die Zutaten hast du schon: `session_id` aus der Tabelle oben und `wichtigster()` aus Notebook 1.

## Und wenn Claude abstürzt?

Dann kommt nie ein `Stop` oder `SessionEnd`. Damit das Licht nicht ewig „arbeitet“, hat jeder Zustand eine **Lebensdauer** (`ttl_s`).

# %% code
for z in ["agent_working", "agent_waiting", "agent_done"]:
    ttl = LOOKS[z].ttl_s
    dauer = "nie von selbst" if ttl is None else (f"{ttl / 60:.0f} min" if ttl >= 120 else f"{ttl:.0f} s")
    print(f"{z:14} verschwindet nach: {dauer}")

# %% md
## Frage: Warum bleibt `agent_waiting` so lange, `agent_done` aber nur ein paar Sekunden?

TIPP: Was ist schlimmer, eine verpasste Frage oder ein grünes Licht zu viel?

ANTWORT: Eine verpasste Frage blockiert die Arbeit, bis man sie bemerkt, also darf das Signal nicht schnell von allein gehen. Erst nach Stunden geht man davon aus, dass die Sitzung abgestürzt oder vergessen ist, sonst würde das Lila irgendwann lügen. „Fertig“ ist nur eine Info: Wer es verpasst, verliert nichts, und ein ewig grünes Licht würde bald übersehen.

## Live: Selbst klingeln

Starte die Bridge in einem **zweiten Terminal** (`start.bat` bzw. `sh start.sh` im Hauptordner) und lass es offen. Dann kannst du selbst so tun, als wärst du Claude. Öffne den Simulator unter http://127.0.0.1:8787 und führe die Zelle aus.

# %% code
import time
import urllib.error
import urllib.request


def klingeln(ereignis, session="notebook1"):
    daten = json.dumps({"hook_event_name": ereignis, "session_id": session, "cwd": "notebook"}).encode()
    anfrage = urllib.request.Request("http://127.0.0.1:8787/hooks/claude", data=daten,
                                     headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(anfrage, timeout=1) as antwort:
            print(ereignis, "→ HTTP", antwort.status, "| Antwort:", repr(antwort.read()))
            return True
    except (ConnectionError, TimeoutError, urllib.error.URLError):
        print("Bridge läuft nicht. Kein Problem, der Rest des Notebooks klappt trotzdem.")
        return False


if klingeln("PermissionRequest"):   # im Simulator blitzt jetzt Lila
    time.sleep(6)
    klingeln("SessionEnd")           # aufräumen, sonst blitzt es bis zu zwei Stunden weiter

# %% md
Die Antwort ist **leer**. Das ist Absicht: Bei unserem curl-Hook wird sie zwar ohnehin verworfen. Hängt man die Bridge aber direkt als HTTP-Hook ein, könnte Claude Code eine JSON-Antwort als Entscheidung lesen (zum Beispiel „Werkzeug blockieren“). Unser Licht soll nur zuschauen, nie eingreifen.

## Vom Notebook in die Bridge

Deine beiden Funktionen gibt es fast genauso in `bridge/agent_light/sources/claude_hooks.py` (`MAP` und `to_state`). Dort stehen noch ein paar Ereignisse mehr, zum Beispiel `elicitation_dialog`, wenn Claude dir eine Rückfrage stellt.

Damit Claude Code wirklich klingelt, trägst du die Hooks einmal ein: `uv run python -m agent_light.install_hooks`. Das schreibt in deine Claude-Einstellungen einen kurzen `curl`-Befehl, der im Hintergrund läuft. Läuft die Bridge nicht, merkt Claude davon nichts.

**Weiter:** [7 · Eine KI, die Fehler erklärt](07_ki_analyse.ipynb)
