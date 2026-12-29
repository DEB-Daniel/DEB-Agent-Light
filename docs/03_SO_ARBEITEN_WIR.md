# So arbeiten wir

Dieses Repo ist aufgebaut wie ein Projekt im Studium oder in einer Firma. Das wirkt am Anfang nach viel, spart aber später Ärger. Hier steht, was die Werkzeuge tun und **warum** wir sie benutzen.

## uv: alle haben dieselbe Umgebung

Ohne Werkzeug installiert jeder Python und Pakete irgendwie, und dann klappt es „bei mir, aber nicht bei dir“. uv löst das:

| Datei | Bedeutung |
|---|---|
| `pyproject.toml` | Welche Pakete das Projekt braucht (z. B. `fastapi`, `pytest`, `jupyterlab`). Von Hand gepflegt. |
| `uv.lock` | Die **exakten** Versionen, die zusammen funktionieren. Erzeugt uv, nie von Hand ändern. |
| `.venv/` | Die Umgebung auf deinem PC. Nicht im Repo, `uv sync` baut sie jederzeit neu. |

Die drei Befehle, die du brauchst:

```bash
uv sync                 # Umgebung passend zu uv.lock einrichten
uv run <befehl>         # einen Befehl in dieser Umgebung ausführen, z. B. uv run pytest
uv add <paket>          # ein neues Paket dauerhaft hinzufügen (ändert pyproject.toml und uv.lock)
```

## Tests: der Computer prüft für dich

Ein **Test** ist ein kleines Programm, das prüft, ob dein Code das Richtige tut. Die Prüfzellen in den Notebooks sind genau das. Für die Bridge liegen die Tests in `bridge/tests/`:

```python
def test_agent_wartet_gewinnt():
    licht = Engine()
    licht.set("build", "ci_failed")
    licht.set("agent", "agent_waiting")
    assert licht.frame()["light"]["state"] == "agent_waiting"
```

Alle Tests laufen mit `uv run pytest`. Ändert jemand später etwas und macht dabei aus Versehen etwas kaputt, merkt es der Test sofort, nicht erst die Person, die das Licht benutzt.

Dazu kommt **ruff**, ein Linter: Er findet Tippfehler, ungenutzte Importe und uneinheitlichen Stil. `uv run ruff check .`

## Git: Speicherstände mit Beschreibung

| Begriff | Bedeutung |
|---|---|
| **Commit** | Ein Speicherstand mit kurzer Nachricht, was sich geändert hat. `git commit -m "Notebook 3 fertig"` |
| **Push** | Deine Commits zu GitHub hochladen. `git push` |
| **Branch** | Ein Seitenzweig, auf dem du etwas ausprobierst, ohne `main` kaputtzumachen. `git switch -c nachtmodus` |
| **Fork** | Deine eigene Kopie eines fremden Repos auf GitHub. |
| **Pull Request (PR)** | Der Vorschlag „bitte übernimm meinen Branch nach `main`“. Andere können ihn anschauen und kommentieren. |

## Der Ablauf: Issue → Branch → Pull Request

So machen wir jede Änderung, auch kleine:

> **In deinem Fork:** Issues sind dort erst mal ausgeschaltet. Einschalten unter **Settings → General → Features → Issues**. Und beim Pull Request oben bei **base repository** deinen eigenen Fork wählen, sonst landet er beim Original.

1. **Issue** auf GitHub: Was soll passieren, woran merkt man, dass es fertig ist? Das zwingt zum Nachdenken, bevor man losprogrammiert.
2. **Branch** mit sprechendem Namen, z. B. `feat/nachtmodus` oder `fix/blinken-zu-schnell`.
3. Kleine **Commits**, jeder für sich verständlich.
4. **Pull Request** mit `Closes #12` in der Beschreibung, dann schließt sich das Issue beim Übernehmen von selbst.
5. Die **CI** läuft (siehe unten). Erst wenn sie grün ist, wird übernommen.

Warum der Aufwand? Weil man in einem halben Jahr noch nachlesen kann, **warum** etwas so ist. Und weil nichts in `main` landet, das die Tests nicht bestanden hat.

## CI: GitHub prüft deine Änderungen

**CI** heißt Continuous Integration. Bei jedem Push auf `main` und in jedem Pull Request startet GitHub einen frischen Rechner, richtet das Projekt mit `uv sync` ein und lässt alles laufen. Die Anweisungen dafür stehen in `.github/workflows/`:

| Workflow | Was er tut |
|---|---|
| `ci.yml` | ruff, alle Tests der Bridge und ein Firmware-Build mit deiner `lampe.ini`. Rot heißt: Etwas ist kaputt. |
| `fortschritt.yml` | Führt deine Notebooks aus und zählt die grünen Haken. Wird nie rot, ist nur deine Übersicht. |
| `betriebssysteme.yml` | Prüft in Pull Requests, ob alles auf Windows, macOS und Linux läuft. |
| `ki-tools.yml` | Prüft jede Woche Codex, Antigravity und Gemini CLI mit den echten Programmen. In Forks aus. |
| `pages.yml` | Baut die Projektseite. In Forks aus. |

Das Ergebnis siehst du im Tab **Actions** und als grüner Haken oder rotes Kreuz neben jedem Commit.

> **Im Studium:** Vorgehensmodelle, Versionsverwaltung mit GitHub, Pull Requests und Testautomatisierung sind Teil von **Produktentwicklung 1** (3. Semester). Softwaretests schreibt man schon in **Informatik 2** (2. Semester).

## Und KI?

Wir haben Agent Light zusammen mit Claude Code gebaut, das sieht man in den Commits. Du darfst KI genauso benutzen. Aber: Was du nicht erklären kannst, hast du nicht gelernt. Lass dir lieber erklären, warum etwas funktioniert, als dir die Lösung hinschreiben zu lassen.
