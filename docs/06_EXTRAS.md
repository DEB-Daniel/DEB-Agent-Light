# Extras: KI-Fehleranalyse, Helligkeit, Nachtmodus

Optional, wenn Notebooks und Lampe laufen.

## KI-Fehleranalyse mit Ollama (kostenlos, lokal)

Notebook 7 zeigt, wie das funktioniert. So schaltest du es in der Bridge ein:

1. [Ollama](https://ollama.com) installieren, dann `ollama pull qwen2.5:3b` (ca. 2 GB).
2. In `bridge/` die Datei `.env.example` nach `.env` kopieren und eintragen:
   ```
   AGENT_LIGHT_REPOS=dein-name/dein-repo
   OLLAMA_MODEL=qwen2.5:3b
   GITHUB_TOKEN=dein-token
   ```
   Den Token brauchst du, sonst gibt GitHub das Log nicht heraus und die KI sieht nur, welcher Schritt fehlgeschlagen ist: GitHub → Settings → Developer settings → Fine-grained tokens, nur dein Repo auswählen, Berechtigung „Actions: Read-only“. Er bleibt in `.env` auf deinem PC.
3. Bridge neu starten. Wird ein Build rot, holt die Bridge das Log, lässt es von der KI erklären und zeigt die Erklärung im Simulator.
4. Wie gut ist dein Modell? `uv run python -m agent_light.eval` prüft typische CI-Fehler und zeigt die Trefferquote.
   Zum Vergleich: `qwen2.5:7b` hat auf einem Laptop mit 4-GB-Grafikkarte 19 von 20 Fällen richtig erkannt (Dezember 2026) und braucht etwa 20 Sekunden pro Log, beim ersten Mal rund eine Minute. Für das kleinere `qwen2.5:3b` haben wir noch keine Messung.

> **Stärkerer PC?** `qwen2.5:7b` braucht ca. 5 GB, ist langsamer und sollte dafür öfter treffen. In `.env` `OLLAMA_MODEL=qwen2.5:7b` eintragen.
>
> **Laptop zu schwach oder zu wenig Platz?** Nimm das kostenlose Kontingent von Google Gemini: Schlüssel bei [Google AI Studio](https://aistudio.google.com/apikey) holen und in `.env` `AGENT_LIGHT_LLM=gemini` und `GEMINI_API_KEY=...` eintragen. Standard ist `gemini-3.5-flash-lite`, stärker und ebenfalls gratis ist `GEMINI_MODEL=gemini-helium`. Die Logs gehen dann allerdings an Google, und im kostenlosen Kontingent darf Google sie zum Verbessern seiner Produkte nutzen.
>
> **Kein eigenes Repo mit roten Builds?** Leg dir ein Test-Repo mit einem absichtlich kaputten Test an, oder probier die KI direkt mit `uv run python -m agent_light.eval` aus.

## Helligkeit und Nachtmodus einstellen

Öffne bei laufender Bridge [localhost:8787/einstellen](http://localhost:8787/einstellen) (im Simulator unten: „Helligkeit & Handy“). Dort stellst du die Helligkeit ein und einen Nachtmodus, der die Lampe zu einer Uhrzeit automatisch dimmt. Die Lampe übernimmt es sofort, gespeichert wird in `bridge/settings.json`.

**Am Handy:** Auf derselben Seite steht am PC ein QR-Code. Mit der Handy-Kamera scannen, fertig. Keine App, kein Konto.

- Handy und PC müssen im selben WLAN sein. Aus dem Internet ist die Seite nicht erreichbar.
- Der QR-Code enthält einen Schlüssel, der **nur** Helligkeit und Nachtmodus ändern darf, nicht das Licht steuern. Neues `AGENT_LIGHT_TOKEN` in `bridge/.env` macht alte QR-Codes ungültig.
- Windows fragt beim ersten Mal nach der Firewall: „Private Netzwerke“ erlauben.

Hakt etwas? [Probleme und Lösungen](04_PROBLEME.md) · Zurück zu den [Ersten Schritten](01_ERSTE_SCHRITTE.md)
