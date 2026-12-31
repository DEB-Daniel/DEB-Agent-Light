# %% md
# 8 · Dein Projekt: Mehrere Agenten, ein Licht

Bis hierhin war alles vorgegeben: Aufgabe, Prüfzelle, grüner Haken. Jetzt kommt **eine** größere Aufgabe, und der letzte Teil davon ist offen. So läuft es auch im Studium: Erst gibt es ein festes Projekt, gegen Ende heißt es „Jetzt entwickelt ihr es in eure Richtung weiter.“ In DEB sind das sogar eigene Module, **Digitales Projekt A** (5. Semester) und **B** (6. Semester).

## Das Problem

Deine Lampe kennt im Moment nur **einen** Agenten (Notebook 6). Linus arbeitet aber gern mit zwei Claude-Fenstern: eins schreibt Tests, das andere baut ein Feature. Fragt Fenster B nach einer Erlaubnis und meldet Fenster A danach „arbeite“, hört das Lila auf zu blitzen. Linus merkt nichts, und B wartet für immer.

**Deine Aufgabe:** Bring Agent Light bei, mehrere Agenten gleichzeitig zu verstehen. Danach entscheidest du selbst, wie die Lampe zeigt, dass mehrere arbeiten.

**Fertig ist es, wenn:**

1. die Lampe weiter lila blitzt, solange **irgendein** Fenster auf dich wartet, egal was die anderen melden,
2. ein Test in `bridge/tests/` genau das prüft und in der CI grün ist,
3. du eine eigene Idee umgesetzt hast, wie man mehrere Agenten auf einen Blick erkennt (Schritt 3, in Stufe 1 reicht die Anzeige im Notebook),
4. `PROJEKT.md` erklärt, was du gebaut hast, mit einem kurzen Video oder GIF vom Simulator oder der echten Lampe,
5. alles per Pull Request in deinem Fork gelandet ist.

Rechne mit ein bis zwei Nachmittagen.

[1] Du bist in Stufe 1. Für dich ist jeder Schritt unten genau beschrieben, inklusive fertigem Code und Test zum Abtippen. Auch für Schritt 3 gibt es einen fertigen Weg, ganz in Python.
[2] Du bist in Stufe 2. Schritt 1 und 2 sind beschrieben, den Test schreibst du mit Vorlage selbst.
[3] Du bist in Stufe 3. Die Schritte sind nur grob beschrieben. Wie du es baust, entscheidest du.

# %% code
import json

from helfer import LOOKS, pruefe, zeige

# %% md
## Schritt 1: Jedes Fenster bekommt eine eigene Quelle

Die Bridge merkt sich pro **Quelle** einen Zustand und zeigt den wichtigsten. Das hast du in Notebook 1 mit `wichtigster()` selbst gebaut. Im Moment heißt die Quelle immer `agent:claude`. Mach daraus pro Fenster eine eigene, zum Beispiel `agent:claude:3f9a1c2e` aus den ersten 8 Zeichen der `session_id`.

TIPP: `text[:8]` sind die ersten 8 Zeichen. Fehlt die `session_id`, nimm `"default"`: `str(nachricht.get("session_id") or "default")`.

# %% code
def quelle(nachricht):
    sid = str(nachricht.get("session_id") or "default")  # LÖSUNG
    return f"agent:claude:{sid[:8]}"                     # LÖSUNG
    #12? sid = str(nachricht.get("session_id") or "default")
    #12? return f"agent:claude:{...}"   # TODO: die ersten 8 Zeichen von sid
    #3? ...   # TODO: pro Fenster eine eigene Quelle

# %% code
from agent_light.engine import Engine
from agent_light.sources import claude_hooks

ablauf = [
    {"hook_event_name": "UserPromptSubmit", "session_id": "aaaa1111-tests"},
    {"hook_event_name": "UserPromptSubmit", "session_id": "bbbb2222-feature"},
    {"hook_event_name": "PermissionRequest", "session_id": "bbbb2222-feature"},
    {"hook_event_name": "PostToolUse", "session_id": "aaaa1111-tests"},   # Fenster A arbeitet weiter
]

licht = Engine()
for n in ablauf:
    z, bekannt = claude_hooks.to_state(n)
    if bekannt and z:
        licht.set(quelle(n), z)
    elif bekannt:
        licht.clear(quelle(n))
    print(f"{n['session_id'][:8]} {n['hook_event_name']:18} → Licht: {licht.frame()['light']['state']}")

pruefe("8 Zeichen", quelle({"session_id": "3f9a1c2e-7b4d"}) == "agent:claude:3f9a1c2e",
       f"Du hast {quelle({'session_id': '3f9a1c2e-7b4d'})!r}. Nimm sid[:8] (die ersten 8), nicht sid[8] (nur das 9. Zeichen).")
pruefe("Zwei Quellen", len(licht.snapshot()) == 2, "Beide Fenster landen noch in derselben Quelle.")
pruefe("Lila blitzt weiter", licht.frame()["light"]["state"] == "agent_waiting",
       "Fenster A hat die Frage von Fenster B überschrieben.")
zeige([licht.frame()["light"]["state"]])

# %% md
## Schritt 2: In die echte Bridge einbauen

Jetzt dieselbe Änderung im echten Code. Arbeite wie im Team: **Issue → Branch → Pull Request** (siehe [So arbeiten wir](../../docs/03_SO_ARBEITEN_WIR.md)). Dafür brauchst du Git (siehe [Erste Schritte](../../docs/01_ERSTE_SCHRITTE.md)).

[12] 1. **Issues einschalten:** In Forks sind Issues erst mal aus. Auf GitHub in deinem Fork **Settings → General → Features → Issues** anhaken.
[12] 2. Mach ein Issue auf: „Mehrere Agenten gleichzeitig anzeigen“. Schreib die fünf Punkte von oben als Checkliste hinein.
[12] 3. Leg im Terminal einen Branch an: `git switch -c mehrere-agenten`
[12] 4. **Erst der Test:** Leg die Testdatei an (unten) und führ `uv run pytest` aus. Ergebnis: `1 failed`. Genau so soll es sein, der Test zeigt den Fehler.
[1] 5. **Dann die Änderung:** Öffne `bridge/agent_light/sources/claude_hooks.py` und such die Funktion `source_id`. Ersetze die Zeile `return f"agent:{tool}"` durch diese zwei Zeilen (Achtung, hier heißt die Nachricht `payload`, nicht `nachricht`, und die Einrückung sind 4 Leerzeichen):
[1]
[1] ```python
[1]     sid = str(payload.get("session_id") or "default")
[1]     return f"agent:{tool}:{sid[:8]}"
[1] ```
[2] 5. **Dann die Änderung:** Öffne `bridge/agent_light/sources/claude_hooks.py` und ändere die Funktion `source_id` so, wie du oben `quelle` gebaut hast. Die Nachricht heißt dort `payload`, den Werkzeugnamen gibt es als `tool`.
[12] 6. Wieder `uv run pytest`. Jetzt ist alles grün.
[12] 7. Committen und hochladen: `git add -A`, `git commit -m "Mehrere Agenten: eigene Quelle pro Fenster"`, `git push -u origin mehrere-agenten`
[12] 8. Auf GitHub den Pull Request öffnen. **Wichtig:** Oben bei **base repository** deinen eigenen Fork `DEIN-NAME/DEB-Agent-Light` wählen, nicht das Original. In die Beschreibung `Closes #1` (deine Issue-Nummer). Wird die CI grün, mergen.
[3] Schreib zuerst einen Test, der den Ablauf von oben nachspielt und rot ist. Dann ändere `source_id` in `bridge/agent_light/sources/claude_hooks.py`, bis er grün ist, und bring beides per Issue, Branch und Pull Request nach `main` deines Forks (Issues musst du im Fork erst einschalten, und der PR geht an deinen Fork, nicht ans Original).
[L] **Musterlösung:** In `source_id` die Zeile `return f"agent:{tool}"` ersetzen durch `sid = str(payload.get("session_id") or "default")` und `return f"agent:{tool}:{sid[:8]}"`. Dazu ein Test wie `test_frage_bleibt_sichtbar`: Fenster A arbeitet (`UserPromptSubmit`), Fenster B fragt (`PermissionRequest`), A meldet `PostToolUse`, das Licht muss `agent_waiting` bleiben. Wer weitergehen will, gibt auch Unteragenten eigene Quellen.

[1] Der Test kommt in eine neue Datei `bridge/tests/test_mehrere_agenten.py`. Tipp ihn genau so ab:
[1]
[1] ```python
[1] from fastapi.testclient import TestClient
[1]
[1] from agent_light.engine import Engine
[1] from agent_light.server import create_app
[1]
[1]
[1] def test_frage_bleibt_sichtbar():
[1]     c = TestClient(create_app(Engine(), token="", tick_s=0, provider=None, repos=[]))
[1]
[1]     def hook(ev, sid):
[1]         c.post("/hooks/claude", json={"hook_event_name": ev, "session_id": sid})
[1]
[1]     hook("UserPromptSubmit", "aaaa1111")
[1]     hook("PermissionRequest", "bbbb2222")
[1]     hook("PostToolUse", "aaaa1111")
[1]     licht = c.get("/state").json()["frame"]["light"]["state"]
[1]     assert licht == "agent_waiting"
[1] ```
[2] Für den Test: Schau dir `bridge/tests/test_server.py` an. Dort zeigt `client()`, wie man die Bridge im Test startet, und `hook()`, wie man eine Hook-Nachricht schickt. Spiel damit den Ablauf von oben nach und prüf am Ende mit `assert`, dass das Licht `agent_waiting` zeigt. Nimm `PostToolUse` statt `PreToolUse` für Fenster A: Ein `PreToolUse` direkt nach einer Frage ignoriert die Bridge absichtlich.

Rot vor der Änderung, grün danach: So weißt du, dass der Test wirklich das prüft, was du gebaut hast. Profis nennen das **testgetriebene Entwicklung**.

## Schritt 3: Dein Dreh

Jetzt weiß die Bridge von mehreren Agenten, aber die Lampe zeigt immer noch nur den wichtigsten. Wie sieht Linus auf einen Blick, **wie viele** Agenten laufen und **welcher** ihn braucht? Ab hier arbeitest du frei, eine Musterlösung gibt es nicht.

Schritt 2 ist gemergt? Dann hol dir den neuen Stand und fang einen neuen Branch an: `git switch main`, `git pull`, `git switch -c mein-dreh`. Am Ende wieder committen, pushen und einen Pull Request in deinem Fork aufmachen.

[1] **Dein Weg in Stufe 1, ganz in Python:** Die Bridge soll in jedem Bild mitschicken, wie viele Agenten laufen, und eine Zelle hier zeigt sie dir live an. Das reicht für Schritt 3.
[1]
[1] 1. Öffne `bridge/agent_light/engine.py` und such die Funktion `frame`. Sie endet mit `return {` … `}`. Füg direkt **vor** der Zeile, in der nur die schließende `}` steht, diese Zeile ein (gleich weit eingerückt wie `"reason":`):
[1]
[1] ```python
[1]             "agenten": sum(1 for e in ranked if e.source.startswith("agent:")),
[1] ```
[1]
[1] 2. Ergänze in `bridge/tests/test_mehrere_agenten.py` einen zweiten Test und führ `uv run pytest` aus:
[1]
[1] ```python
[1] def test_agenten_zaehlen():
[1]     licht = Engine()
[1]     licht.set("agent:claude:aaaa1111", "agent_working")
[1]     licht.set("agent:claude:bbbb2222", "agent_waiting")
[1]     licht.set("ci:mein-repo", "ci_running")
[1]     assert licht.frame()["agenten"] == 2
[1] ```
[1]
[1] 3. Beende die Bridge, falls sie noch läuft (Fenster schließen oder `Strg` + `C`), und starte sie neu (`start.bat` bzw. `sh start.sh`), sonst läuft noch der alte Code. Öffne dann zwei Claude-Fenster, oder klingel wie in Notebook 6 mit zwei `session`-Namen, die sich schon in den ersten 8 Zeichen unterscheiden: `klingeln("UserPromptSubmit", "aaaa1111")` und `klingeln("PermissionRequest", "bbbb2222")`. Führ dann die Zelle unten aus. Sie zeigt jeden Agenten als eigenen Punkt.
[1] 4. Notier in `PROJEKT.md`, wie die Lampe das zeigen könnte (zum Beispiel „einmal Blitzen pro Agent“). Bauen musst du das in Stufe 1 nicht.
[23] Weiter unten stehen eine Beispielaufgabe, mit der du starten kannst, und eine Zusatzaufgabe zum Weiterbauen. Die Zelle hier zeigt dir live, welche Agenten die Bridge gerade kennt. Das hilft beim Testen, egal was du baust.

# %% code
import urllib.error
import urllib.request

from helfer import REPO


def token():
    """Die Bridge legt beim ersten Start ein Token in .env ab. Debug-Daten wie /state gibt es nur damit."""
    for env in (REPO / ".env", REPO / "bridge" / ".env"):
        for zeile in env.read_text(encoding="utf-8").splitlines() if env.exists() else []:
            if zeile.startswith("AGENT_LIGHT_TOKEN="):
                return zeile.split("=", 1)[1].split()[0]
    return ""


try:
    anfrage = urllib.request.Request("http://127.0.0.1:8787/state", headers={"Authorization": f"Bearer {token()}"})
    with urllib.request.urlopen(anfrage, timeout=2) as antwort:
        stand = json.loads(antwort.read())
    agenten = [s for s in stand["sources"] if s["source"].startswith("agent:")]
    print(f"{len(agenten)} Agenten. Die Bridge meldet:", stand["frame"].get("agenten", "noch kein Feld agenten"))
    for a in agenten:
        print(a["source"], a["state"])
    zeige([a["state"] for a in agenten] or ["idle"])
except urllib.error.HTTPError as fehler:
    print(f"Die Bridge antwortet mit {fehler.code}. Bei 401 passt das Token nicht: Steht AGENT_LIGHT_TOKEN in .env?")
except (ConnectionError, TimeoutError, urllib.error.URLError):
    print("Bridge läuft nicht. Starte sie mit start.bat bzw. sh start.sh und führ die Zelle nochmal aus.")

# %% md
[1] ## Wenn du mehr willst
[1]
[1] Ab hier ist alles freiwillig.
[1]
### Beispielaufgabe: Jeder Agent bekommt sein Stück vom Ring

Teil den Ring in so viele Stücke, wie Agenten laufen. Bei zwei Agenten bekommt jeder eine Hälfte. Jedes Stück zeigt den Zustand seines Agenten: Wartet einer auf dich, blitzt sein Stück zweimal lila, die anderen laufen ruhig weiter.

Fertig ist die Beispielaufgabe, wenn
- ein Test prüft, dass bei zwei Agenten jeder seine eigene Hälfte bekommt,
- der Simulator es zeigt (und deine Lampe, falls du sie gebaut hast),
- drei Personen ohne Erklärung richtig sagen, welcher Agent gerade wartet.

Damit machst du im Kleinen, was im Studium dran ist: Daten und Tests (Informatik, Produktentwicklung), LEDs ansteuern (Technische Informatik, IoT Anwendungen) und ein kurzer Test mit echten Menschen (NutzerInnenverhalten). Wie weit du gehst, entscheidest du: nur im Simulator, auf der echten Lampe oder mit einer eigenen Farbe pro Werkzeug.

# %% md
### Zusatzaufgabe: Die Lampe meldet sich auch mit Ton

Licht siehst du nur, wenn du hinschaust. Mit einem kleinen Summer hörst du auch in der Küche, dass ein Agent dich braucht. Entwirf drei Töne, die man ohne Hinsehen unterscheiden kann: „Ich brauche dich“, „Fertig“ und „Fehler“.

Zwei davon sind schon vorbereitet: Die Bridge schickt bei `agent_waiting` und `ci_failed` einen Ton mit. Hör sie dir im Simulator an (Knopf **Ton aus** anklicken). „Fertig“ ist noch stumm, und in der Firmware ist der Summer ausgeschaltet. Bauteil, Pin und Schalter stehen in [Hardware: Summer](../../docs/02_HARDWARE.md#extra-summer). Ohne Lampe geht die Aufgabe auch ganz im Simulator.

Fertig ist die Zusatzaufgabe, wenn
- ein Test prüft, dass „Fertig“ einen eigenen Ton mitschickt,
- drei Personen mit geschlossenen Augen richtig sagen, welcher Ton was bedeutet,
- man den Ton abschalten kann, denn nachts oder in der Bibliothek stört er.

Zum Knobeln: Der Ton kommt nur, wenn sich das angezeigte Licht ändert. Was hörst du, wenn schon ein Agent wartet und ein zweiter dazukommt?

[12] Wo was passiert: Welcher Zustand welchen Ton hat, steht in `bridge/agent_light/states.py` (letzter Wert, `sound`). Dieselbe Tabelle steckt als Kopie in `simulator/index.html`, ein Test passt auf, dass beide gleich bleiben. Wie ein Ton klingt, steht in der Funktion `beep`, einmal im Simulator und einmal in `firmware/src/main.cpp`. Einen neuen Tonnamen trägst du auch in `protocol/schema.json` bei `sound` ein.

# %% md
### Oder deine eigene Aufgabe

Du hast eine bessere Idee? Dann nimm die. Zum Beispiel die Zahl der laufenden Agenten anzeigen oder ein weiteres Werkzeug mit Hooks anbinden (Codex und Antigravity sind schon eingebaut, zum Abschauen). Es muss nur zur Frage oben passen, und du schreibst in `PROJEKT.md`, woran man sieht, dass es funktioniert.

Denk dabei an Notebook 1 und 5: Ein Signal ist nur gut, wenn man es sofort versteht und sich nicht daran gewöhnt. Teste deine Idee an einer anderen Person: Versteht sie ohne Erklärung, was die Lampe zeigt?

[12] Wo was passiert: Die Bridge baut die Bilder in `bridge/agent_light/engine.py` (Funktion `frame`, die Liste aller Quellen liefert `snapshot`), der Simulator zeichnet sie in `simulator/index.html` (JavaScript), die Lampe in `firmware/src/main.cpp` und `firmware/src/anim.h` (C++).

**Stolperfalle:** Hängt die Lampe am USB-Kabel, schickt die Funktion `message` in `bridge/agent_light/sinks_serial.py` nur ausgewählte Felder weiter. Ein neues Feld musst du auch dort eintragen, sonst sieht es nur der Simulator.

# %% md
## Frage: Was ist deine Idee, und woran misst du, ob sie funktioniert?

ANTWORT: Hier gibt es keine Musterlösung. Ein Beispiel: „Ring teilen. Fertig, wenn drei Testpersonen ohne Erklärung richtig sagen, welcher von zwei Agenten wartet, und wenn ein Test prüft, dass jeder Agent sein eigenes Ringstück bekommt.“

# %% code
from pathlib import Path

from helfer import REPO

projekt = REPO / "PROJEKT.md"
print(projekt.read_text(encoding="utf-8")[:800] if projekt.exists() else "PROJEKT.md fehlt im Hauptordner.")

# %% md
## Zeig, was du gebaut hast

Dein Fork ist öffentlich und gehört dir. Er zeigt, dass du ein Projekt durchgezogen und selbstständig weiterentwickelt hast. Ein Video für `PROJEKT.md`: unter Windows nimmt `Win` + `Alt` + `R` das aktive Fenster auf. Beim Bearbeiten von `PROJEKT.md` auf GitHub ziehst du das Video einfach ins Textfeld (bis 10 MB).

- **Zeig es uns:** Bring deine Lampe zum Studieninfotag mit oder schick den Link zu deinem Fork an den Studiengang (Kontakt auf der [Studiengangsseite](https://www.hs-esslingen.de/wirtschaft-und-technik/studienangebot/bachelorstudiengaenge/digital-engineering-b-eng)). Wir freuen uns über jedes Projekt. Auch für ein Praktikum oder eine Bewerbung anderswo ist ein eigenes Repo ein gutes Beispiel.
- **Fragen zum Studium?** Komm zum [Studieninfotag](https://www.hs-esslingen.de/studium/studienorientierung/studieninfotag) oder zu einer [Schnuppervorlesung](https://www.hs-esslingen.de/netzwerke/schuelerinnen-und-schueler/schnuppervorlesung) und bring deine Lampe mit. Infos zum Studiengang: [Digital Engineering (B.Eng.) in Göppingen](https://www.hs-esslingen.de/wirtschaft-und-technik/studienangebot/bachelorstudiengaenge/digital-engineering-b-eng).
- **Hobby zum Beruf machen?** Digital Engineering studierst du in Göppingen. DEB ist zulassungsfrei, du [schreibst dich direkt ein](https://www.hs-esslingen.de/studium/bewerbung-und-studienbeginn/online-bewerben), ohne NC und ohne Auswahlverfahren.

Du hast in diesen Notebooks Elektrotechnik, Physik, Elektronik, Technische Informatik, Produktentwicklung und KI angefasst. Im Studium wird aus jedem davon ein ganzes Modul. Wenn dir das Spaß gemacht hat, könnte DEB zu dir passen.
