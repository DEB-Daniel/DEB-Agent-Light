# Erste Schritte

Von „nichts installiert“ bis zum ersten grünen Haken. Dauert etwa 15 Minuten.

## 1. uv installieren

[uv](https://docs.astral.sh/uv/) ist ein Werkzeug, das Python, alle Pakete und eine eigene Umgebung für dieses Projekt einrichtet. Ein Befehl, und alle im Team haben exakt dieselben Versionen. Darum nutzen wir es auch an der Hochschule.

**Windows** (PowerShell oder Eingabeaufforderung):

```powershell
winget install astral-sh.uv
```

Klappt `winget` nicht, geht es auch so (in PowerShell):

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**macOS / Linux:**

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Danach ein **neues** Terminal öffnen und prüfen: `uv --version`.

**Git** brauchst du fürs Speichern auf GitHub und für die Abschlussaufgabe. Windows: `winget install Git.Git`, macOS: beim ersten `git` im Terminal fragt der Mac selbst, ob er es installieren soll. Danach wieder ein neues Terminal und prüfen: `git --version`.

## 2. Forken und klonen

1. Auf GitHub oben rechts **Fork** klicken. Jetzt gibt es `github.com/DEIN-NAME/DEB-Agent-Light`.
2. In deinem Fork den Tab **Actions** öffnen und auf **I understand my workflows, go ahead and enable them** klicken. Sonst laufen Tests und Fortschritt nicht. GitHub schaltet das bei Forks erst mal aus.
3. Klonen:

```bash
git clone https://github.com/DEIN-NAME/DEB-Agent-Light
cd DEB-Agent-Light
```

Kein Git? Auf deinem Fork **Code → Download ZIP**, entpacken. Der Ordner heißt dann `DEB-Agent-Light-main`. Damit gehen alle Notebooks. Für Fortschritt auf GitHub und die Abschlussaufgabe in Notebook 8 brauchst du später aber Git, dann klonst du deinen Fork einfach noch mal richtig.

**Ein Terminal im richtigen Ordner öffnen:** Unter Windows den Ordner im Explorer öffnen, oben in die Adresszeile `cmd` tippen und Enter drücken. Unter macOS Rechtsklick auf den Ordner → **Dienste → Neues Terminal beim Ordner**. Alle Befehle ab hier tippst du in dieses Terminal.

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

Es öffnet sich ein Terminal-Fenster und der Browser mit http://127.0.0.1:8787. **Lass das Terminal offen**, es ist die Bridge. Beenden kannst du sie mit `Strg` + `C` oder indem du das Fenster schließt. Meldet sie „Agent Light läuft schon“, läuft sie schon in einem anderen Fenster.

Im Browser steht oben „mit Bridge verbunden“. Klick auf **Demo abspielen** und schau dir alle Zustände an. In Notebook 6 lässt du das Licht dann selbst klingeln.

Nur mal schauen, ohne etwas zu installieren: der [Simulator online](https://deb-daniel.github.io/DEB-Agent-Light/simulator/).

## 6. Fortschritt speichern

Einmal vorher sagen, wer du bist (Name und E-Mail landen in deinen Commits, die E-Mail kann auch die `noreply`-Adresse aus deinen GitHub-Einstellungen sein):

```bash
git config --global user.name "Dein Name"
git config --global user.email "du@example.com"
```

Dann nach jedem Notebook:

```bash
git add notebooks
git commit -m "Notebook 2 fertig"
git push
```

Beim ersten `git push` öffnet sich ein Fenster zum Anmelden bei GitHub. Danach merkt sich dein PC das.

Auf GitHub unter **Actions → Fortschritt** siehst du dann, wie viele Prüfungen grün sind. Ohne GitHub geht es auch: `uv run python werkzeug/fortschritt.py notebooks/1-einfach` (oder deine Stufe). Was Commit und Push genau sind: [So arbeiten wir](03_SO_ARBEITEN_WIR.md).

## Dein KI-Tool verbinden (optional)

Hast du Claude Code, Codex (ChatGPT) oder Antigravity (Gemini, mit Google-Konto kostenlos)? Dann reagiert das Licht auf deinen echten Agenten:

1. KI-Tool installieren und einmal anmelden. Die Befehle für jedes Tool stehen in [Dein KI-Tool verbinden](05_KI_VERBINDEN.md).
2. `start.bat` doppelklicken und offen lassen (Linux/macOS: `sh start.sh`).
3. `verbinden.bat` doppelklicken (Linux/macOS: `sh verbinden.sh`). Es findet dein Tool und trägt die Hooks ein.
4. KI-Tool neu starten. Nur bei Codex: einmal `/hooks` eingeben und die Hooks freigeben.

Deine bisherigen Einstellungen bleiben erhalten, eine Sicherung `.bak` wird angelegt. Wie das intern funktioniert, baust du in Notebook 6 selbst nach.

Hakt etwas? [Probleme und Lösungen](04_PROBLEME.md)

**Weiter:** [Hardware](02_HARDWARE.md), sobald du Teile hast. Bis dahin: Notebooks.
