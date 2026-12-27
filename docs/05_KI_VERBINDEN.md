# Dein KI-Tool verbinden

Optional. Damit reagiert das Licht auf deinen echten Agenten statt nur auf den Simulator. Übernommen aus der [Bauanleitung](https://github.com/DEB-Daniel/Agent-Light/blob/main/docs/ANLEITUNG.md) der fertigen Lösung.

Dein KI-Tool kann bei jedem Schritt eine kleine Nachricht an die Bridge schicken (*Hooks*). Du musst dafür nichts programmieren: Ein Doppelklick trägt alles ein.

| Tool | Was es kostet (Stand Dezember 2026) | Anleitung |
|---|---|---|
| **Claude Code** | Claude-Abo ab Pro, im kostenlosen Konto nicht enthalten | [Claude](#claude-claude-code) |
| **Codex** (ChatGPT) | im Terminal ab ChatGPT Plus, in der Desktop-App nach und nach auch kostenlos | [ChatGPT](#chatgpt-codex) |
| **Antigravity** (Gemini) | kostenlos mit privatem Google-Konto | [Gemini](#gemini-antigravity) |

Kein KI-Tool? Überspring den Schritt, alles andere funktioniert trotzdem. Die normalen Chats auf claude.ai, chatgpt.com und gemini.google.com können keine Hooks, das Licht zeigt sie nicht an.

## So geht es, für alle drei gleich

1. **KI-Tool installieren** und einmal starten, damit du angemeldet bist. Die Befehle stehen unten beim jeweiligen Tool.
2. **Agent Light starten:** `start.bat` doppelklicken (Linux/macOS: `sh start.sh`). Lass das Fenster offen.
3. **Verbinden:** `verbinden.bat` doppelklicken (Linux/macOS: `sh verbinden.sh`). Das Skript sucht die Tools auf deinem PC, verbindet alle, die es findet, und sagt dir, was noch fehlt.
4. **KI-Tool neu starten**, denn Hooks werden nur beim Start gelesen.
5. **Testen:** Gib dem Tool eine Aufgabe, zum Beispiel „Leg eine Datei hallo.txt an“.

Das solltest du sehen, auf der Lampe und im Simulator auf http://localhost:8787:

| Moment | Licht |
|---|---|
| Das Tool arbeitet | läuft gedimmt lila |
| Es fragt dich um Erlaubnis | blitzt zweimal hell lila, dann Pause |
| Es ist fertig | blitzt grün |

Alle Farben stehen im [Farbplan](FARBPLAN.md). Mehrere Tools gleichzeitig sind kein Problem, jede Sitzung zählt für sich.

Deine bisherigen Einstellungen bleiben erhalten, vorher wird eine Sicherung `.bak` angelegt. Läuft Agent Light nicht, arbeitet dein KI-Tool normal weiter. Es zählen nur Sitzungen auf diesem PC. Für Claude in der Cloud gibt es einen Umweg, siehe [Cloud-Sitzungen](https://github.com/DEB-Daniel/Agent-Light/blob/main/docs/CLOUD.md).

## Claude (Claude Code)

1. Installieren, im Terminal:
   ```powershell
   irm https://claude.ai/install.ps1 | iex
   ```
   Linux/macOS: `curl -fsSL https://claude.ai/install.sh | bash`
2. Nur Windows: [Git for Windows](https://git-scm.com/download/win) installieren. Unsere Hooks laufen in dessen Git Bash.
3. `claude` eintippen und mit deinem Claude-Konto anmelden.
4. Agent Light starten, `verbinden.bat` doppelklicken, Claude Code neu starten.

Das gilt im Terminal und in der Desktop-App. Hast du etwas erlaubt, blitzt das Licht weiter, bis dieser Schritt fertig ist: Claude Code meldet das Erlauben selbst nicht.

**Bonus:** Claude soll dich selbst rufen können, wenn es eine Entscheidung braucht? `verbinden.bat` gibt dafür am Ende einen fertigen Befehl aus (`claude mcp add …`). Einfach ins Terminal kopieren.

## ChatGPT (Codex)

1. Installieren, im Terminal:
   ```powershell
   powershell -ExecutionPolicy ByPass -c "irm https://chatgpt.com/codex/install.ps1 | iex"
   ```
   Linux/macOS: `curl -fsSL https://chatgpt.com/codex/install.sh | sh`
2. `codex` eintippen und „Sign in with ChatGPT“ wählen.
3. Agent Light starten, `verbinden.bat` doppelklicken, Codex neu starten.
4. **Wichtig:** In Codex `/hooks` eingeben und die Hooks von Agent Light freigeben. Vorher führt Codex sie nicht aus. In der Desktop-App findest du das unter „Settings“, „Hooks“. Nötig ist das nur einmal, und nochmal, wenn du den Ordner von Agent Light verschiebst.

## Gemini (Antigravity)

Antigravity ist der Nachfolger der Gemini CLI. Die [Gemini CLI](https://github.com/google-gemini/gemini-cli) selbst geht seit Juni 2026 nicht mehr mit einem privaten Google-Konto, nur noch mit bezahltem API-Schlüssel oder Firmenlizenz. Wer so etwas hat: `verbinden.bat` erkennt auch sie.

1. Installieren, im Terminal:
   ```powershell
   irm https://antigravity.google/cli/install.ps1 | iex
   ```
   Linux/macOS: `curl -fsSL https://antigravity.google/cli/install.sh | bash`
2. `agy` eintippen und mit deinem Google-Konto anmelden.
3. Agent Light starten, `verbinden.bat` doppelklicken, Antigravity neu starten.

Für offene Erlaubnis-Fragen hat Antigravity keinen Hook. Agent Light nutzt dafür die Statuszeile im Terminal, dort steht dann „Agent Light“. In der Antigravity-App gibt es diese Statuszeile nicht: Dort siehst du nur „arbeitet“ und „fertig“. Hast du schon eine eigene Statuszeile, bleibt sie, und das Licht meldet keine Erlaubnis-Fragen.

## Was wir getestet haben

| Tool | arbeitet, fertig | fragt um Erlaubnis | Wie geprüft |
|---|---|---|---|
| Claude Code | ✓ | ✓ | täglich im Einsatz unter Windows |
| Codex CLI | ✓ | ✓ | echtes Programm, Windows und Linux |
| Antigravity CLI | ✓ | noch nicht mit dem echten Programm | echtes Programm, Windows und Linux |
| Gemini CLI | ✓ | ✓ | echtes Programm, Windows und Linux |

Codex, Antigravity und Gemini CLI prüft ein [automatischer Test](https://github.com/DEB-Daniel/Agent-Light/blob/main/.github/workflows/ki-tools.yml) jede Woche. Das Programm, die Hooks und die Bridge sind dabei echt, nur das Sprachmodell ist nachgespielt. Noch nicht getestet: ein echtes ChatGPT- oder Google-Konto, die Freigabe über `/hooks` in Codex (der Test überspringt sie), die Desktop-Apps von Codex und Antigravity und alles unter macOS. Klappt etwas bei dir nicht? Schreib uns ein [Issue](https://github.com/DEB-Daniel/Agent-Light/issues).

## Es leuchtet nicht?

| Was du siehst | Was hilft |
|---|---|
| „Kein KI-Tool gefunden“ | Das Tool installieren, einmal starten, dann `verbinden.bat` nochmal |
| „Agent Light läuft gerade nicht“ | `start.bat` doppelklicken und das Fenster offen lassen |
| Nichts passiert | Das KI-Tool ganz beenden und neu starten. Bei Codex `/hooks` prüfen |
| Claude Code unter Windows: nichts passiert | Git for Windows fehlt. Installieren, dann Claude Code neu starten |
| Simulator leuchtet, Lampe nicht | Es liegt an der Lampe, weiter mit [Schritt 4](02_HARDWARE.md) |
| Blitzt weiter lila, obwohl nichts offen ist | Eine abgebrochene Frage meldet nicht jedes Tool. Die nächste Aufgabe oder „Licht zurücksetzen“ im Simulator (Taste 0) räumt auf |
| Ordner von Agent Light verschoben | `verbinden.bat` nochmal doppelklicken |

## Wieder trennen

Im Ordner von Agent Light ein Terminal öffnen und `.\verbinden.bat --remove` eintippen (Linux/macOS: `sh verbinden.sh --remove`). Das entfernt nur unsere Einträge.

<details><summary>Lieber von Hand oder nur für ein Projekt?</summary>

`verbinden.bat` startet diesen Befehl im Ordner `bridge/` (ohne uv: venv aktivieren und `uv run` weglassen):

```bash
uv run python -m agent_light.install_hooks            # alle gefundenen Tools
uv run python -m agent_light.install_hooks --codex    # nur eins: --claude, --codex, --antigravity, --gemini
uv run python -m agent_light.install_hooks --dry-run  # nur zeigen, nichts ändern
uv run python -m agent_light.install_hooks --claude --project "C:\Pfad\zu\deinem\Projekt"
```

| Tool | Datei |
|---|---|
| Claude Code | `~/.claude/settings.json`, Beispiel: [`examples/claude-settings.json`](../examples/claude-settings.json) |
| Codex | `~/.codex/hooks.json` |
| Antigravity | `~/.gemini/config/hooks.json` und die Statuszeile in `~/.gemini/antigravity-cli/settings.json` |
| Gemini CLI | `~/.gemini/settings.json` |
</details>

## Eigene Skripte

Jedes Programm kann das Licht steuern, zum Beispiel ein eigenes Skript, ein anderer Agent oder ein zeitgesteuerter Auftrag (Cronjob):

```bash
curl -X POST localhost:8787/events -H "Content-Type: application/json" \
     -d '{"source":"mein-skript","state":"agent_waiting","detail":"Kaffee ist fertig"}'
```

Unter Windows (PowerShell):

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:8787/events -ContentType application/json `
  -Body '{"source":"mein-skript","state":"agent_waiting","detail":"Kaffee ist fertig"}'
```

Mit `"state":"idle"` geht es wieder aus. Alle Zustände stehen in [`states.py`](../bridge/agent_light/states.py).

Hakt etwas? [Probleme und Lösungen](04_PROBLEME.md) · Zurück zu den [Ersten Schritten](01_ERSTE_SCHRITTE.md)
