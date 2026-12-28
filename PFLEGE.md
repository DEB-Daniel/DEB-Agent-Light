# Pflege des Lern-Repos

Diese Datei gibt es nur auf dem Branch `loesungen`. Hier liegen die Quelltexte der Notebooks, denn sie enthalten die Lösungen.

## Wo liegt was?

| Was | Wo gepflegt |
|---|---|
| Notebooks (alle Stufen und Lösungen) | `quelle/NN_*.py` hier auf `loesungen`, gebaut mit `werkzeug/bauen.py` |
| Code (bridge, firmware, simulator), Anleitungen, Seiten | direkt auf `main`, per Pull Request |

Die Lernfassung kennt nur einen Agenten. Mehrere Agenten sind die Abschlussaufgabe in Notebook 8. Bau also keinen Code für mehrere Agenten in `main` ein.

## Marker in `quelle/`

- Code: `# LÖSUNG` steht nur in der Lösung. `#? ` steht in allen Aufgaben, `#12? ` nur in Stufe 1 und 2, `#3? ` nur in Stufe 3.
- Text: `TIPP:` (Stufe 1 offen, sonst eingeklappt), `ANTWORT:` (nur Lösung), `[1] `, `[23] `, `[L] ` für Zeilen einzelner Stufen.
- Kästen **Im Studium** nennen nur Module, die in SPO und Modulhandbuch DEB belegt sind.

## Ein Notebook ändern

```bash
git switch loesungen && git pull
# quelle/NN_*.py bearbeiten
uv run python werkzeug/bauen.py .                     # baut notebooks/ und loesungen/ neu
uv run python werkzeug/fortschritt.py loesungen --streng
git switch -c fix/notebook-x && git commit -am "…"   # PR gegen loesungen
```

Danach die Aufgaben nach `main` bringen: Branch von `main`, dann `git checkout origin/loesungen -- notebooks`, PR gegen `main`.

## main nach loesungen bringen

Nach jeder Änderung an `main`: `main` in `loesungen` mergen (`git switch loesungen && git merge origin/main`). Bei Konflikten in `notebooks/` gilt die Fassung aus `loesungen`.

Der Ablauf **Quelle** prüft bei jedem Push auf `loesungen`, dass die Notebooks zum Quelltext passen und alle Lösungen durchlaufen.
