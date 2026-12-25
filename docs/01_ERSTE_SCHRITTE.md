# Erste Schritte

Von „nichts installiert“ bis zum ersten grünen Haken. Dauert etwa 15 Minuten.

## 1. uv installieren

[uv](https://docs.astral.sh/uv/) ist ein Werkzeug, das Python, alle Pakete und eine eigene Umgebung für dieses Projekt einrichtet. Ein Befehl, und alle im Team haben exakt dieselben Versionen. Darum nutzen wir es auch an der Hochschule.

**Windows** (PowerShell oder Eingabeaufforderung):

```powershell
winget install astral-sh.uv
```

**macOS / Linux:**

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Danach ein **neues** Terminal öffnen und prüfen: `uv --version`.

## 2. Forken und klonen

1. Auf GitHub oben rechts **Fork** klicken. Jetzt gibt es `github.com/DEIN-NAME/DEB-Agent-Light`.
2. Klonen:

```bash
git clone https://github.com/DEIN-NAME/DEB-Agent-Light
cd DEB-Agent-Light
```

Kein Git? Auf deinem Fork **Code → Download ZIP**, entpacken, im Ordner ein Terminal öffnen. Dann fehlt dir nur das Hochladen am Ende, das kannst du später nachholen.

## 3. Einrichten

```bash
uv sync
```

Beim ersten Mal lädt uv Python und alle Pakete (1 bis 2 Minuten). Alles landet im Ordner `.venv` in deinem Projekt, dein restlicher PC bleibt unberührt.

## 4. Notebooks öffnen

**Im Browser (Jupyter Lab):**

```bash
uv run jupyter lab
```

Links im Dateibaum `notebooks`, dann deine Stufe, dann `00_start.ipynb`.

**In VS Code:** Ordner öffnen, Erweiterungen **Python** und **Jupyter** installieren, `00_start.ipynb` anklicken, oben rechts als Kernel `.venv` wählen.

Eine Zelle führst du mit `Shift` + `Enter` aus. Erscheint `✓ Python 3.11 oder neuer`, bist du startklar.

## 5. Simulator starten

Der Simulator zeigt das Licht im Browser, ganz ohne Hardware.

- **Windows:** `start.bat` doppelklicken
- **macOS / Linux:** `sh start.sh`
- oder von Hand: `uv run agent-light --open`

Es öffnet sich http://localhost:8787. Oben steht „mit Bridge verbunden“. Klick auf **Demo abspielen** und schau dir alle Zustände an. In Notebook 6 lässt du das Licht dann selbst klingeln.

Nur mal schauen, ohne etwas zu installieren: der [Simulator online](https://deb-daniel.github.io/agent-tower/simulator/).

## 6. Fortschritt speichern

Nach jedem Notebook:

```bash
git add notebooks
git commit -m "Notebook 2 fertig"
git push
```

Auf GitHub unter **Actions → Fortschritt** siehst du dann, wie viele Prüfungen grün sind. Was Commit und Push genau sind: [So arbeiten wir](03_SO_ARBEITEN_WIR.md).

## Claude Code verbinden (optional)

Hast du [Claude Code](https://claude.com/claude-code), trägt ein Befehl die Hooks ein, und das Licht reagiert ab sofort auf deinen echten Agenten:

```bash
uv run python -m agent_light.install_hooks
```

Für die kostenlose [Gemini CLI](https://github.com/google-gemini/gemini-cli): `--gemini` anhängen. Deine bisherigen Einstellungen bleiben erhalten, eine Sicherung `.bak` wird angelegt. Wie das intern funktioniert, baust du in Notebook 6 selbst nach.

Hakt etwas? [Probleme und Lösungen](04_PROBLEME.md)

**Weiter:** [Hardware](02_HARDWARE.md), sobald du Teile hast. Bis dahin: Notebooks.
