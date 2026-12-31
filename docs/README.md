# Alle Anleitungen

Du musst nicht alles lesen. Zum Anfangen reichen die [Ersten Schritte](01_ERSTE_SCHRITTE.md), danach die [Notebooks](../notebooks/).

| Wann | Anleitung | Darum geht es |
|---|---|---|
| **Zuerst** | [Was du brauchst](00_VORAUSSETZUNGEN.md) | Software, Hardware, Einkaufsliste mit Links |
| | [Erste Schritte](01_ERSTE_SCHRITTE.md) | Installieren, forken, Notebooks und Simulator starten, 15 Minuten |
| **Wenn du die Lampe baust** | [Hardware](02_HARDWARE.md) | Verkabeln, einstellen, Firmware aufspielen, ins Gehäuse einbauen |
| | [Gehäuse](../gehaeuse/README.md) | Druckdateien, CAD-Dateien, Druckeinstellungen |
| | [KI-Tool verbinden](05_KI_VERBINDEN.md) | Claude Code, Codex oder Antigravity steuern das Licht |
| **Wenn du Code änderst** | [So arbeiten wir](03_SO_ARBEITEN_WIR.md) | uv, Tests, Git, Issue, Branch und Pull Request |
| **Wenn etwas hakt** | [Probleme und Lösungen](04_PROBLEME.md) | Sortiert nach Einrichten, Notebooks, GitHub, Lampe und KI |
| **Zum Nachschlagen** | [Farbplan](FARBPLAN.md) | Was jede Farbe bedeutet und warum |
| | [Extras](06_EXTRAS.md) | Fehleranalyse mit lokaler KI, Helligkeit, Nachtmodus |
| | [Cloud-Sitzungen](CLOUD.md) | Nur für Claude auf claude.ai/code |

## Was liegt in welchem Ordner?

| Ordner | Inhalt |
|---|---|
| [`notebooks/`](../notebooks/) | Der Lernpfad in drei Stufen |
| [`bridge/`](../bridge/) | Python-Programm auf deinem PC: Hooks, Zustände, Simulator-Server, Tests |
| [`firmware/`](../firmware/) | Code für den ESP (PlatformIO) |
| [`gehaeuse/`](../gehaeuse/) | Gehäuse zum Drucken (3MF) und Weiterbauen (STEP) |
| [`simulator/`](../simulator/index.html) | Das Licht im Browser, ersetzt die Hardware |
| [`examples/`](../examples/) | Beispiel für die Hook-Einstellungen von Claude Code |
| [`protocol/`](../protocol/) | Welche Nachrichten Bridge und Lampe austauschen (JSON-Schema) |
| [`werkzeug/`](../werkzeug/) | Fortschritt prüfen |
| [`PROJEKT.md`](../PROJEKT.md) | Deine offene Aufgabe, von dir ausgefüllt |
| `start`, `stop`, `verbinden` | Bridge und Simulator starten oder beenden, KI-Tool verbinden. Windows: `.bat` doppelklicken, macOS und Linux: `sh start.sh`, `sh verbinden.sh`, beenden mit `Strg` + `C` |
