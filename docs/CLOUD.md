# Cloud-Sitzungen (optional)

Für alle, die Claude auch auf claude.ai/code arbeiten lassen. Für Sitzungen auf deinem PC brauchst du das nicht, dafür reicht [Dein KI-Tool verbinden](05_KI_VERBINDEN.md).

> **Getestet:** „arbeitet“, „wartet“ und „fertig“ kommen aus einem Cloud-Thread eines Projekts an der Lampe an.

Claude-Sitzungen auf claude.ai/code laufen nicht auf deinem PC. Sie melden sich deshalb über den kostenlosen Dienst [ntfy.sh](https://ntfy.sh), und deine Bridge holt die Meldungen dort ab. Von außen greift dabei niemand auf deinen PC zu.

**Was dabei nach draußen geht:** nur ein Wort und eine Zufallsnummer, zum Beispiel `wartet 3fa9c1d2`. Keine Texte, keine Titel, keine Projektnamen. ntfy speichert die Meldungen etwa 12 Stunden und sieht wie jeder Server die IP-Adressen. Wer deinen Kanalnamen kennt, kann mitlesen und falsche Zustände schicken. Er ist deshalb lang und zufällig und gehört nicht in ein Repo.

1. Im Ordner `bridge/` den geheimen Kanal und das Plugin anlegen:
   ```bash
   uv run python -m agent_light.sources.cloud
   ```
2. Bridge neu starten.
3. `bridge/cloud-einrichtung.txt` öffnen. Dort stehen die Einträge für deine Cloud-Umgebung auf claude.ai/code: eine Umgebungsvariable und, falls nötig, die erlaubte Domain `ntfy.sh`.
4. Auf [claude.ai/customize/plugins](https://claude.ai/customize/plugins) „Add“ und „Upload plugin“ wählen und `bridge/agent-light-cloud.zip` hochladen. Der Kanalname steht nicht in der Datei.

Beides gilt für neue Sitzungen. Das Nutzungslimit kennt das Plugin ab Version 1.2.0. Hast du ein älteres hochgeladen, lade die Datei nach Schritt 1 neu hoch. Das Plugin ist nötig, weil Projekt-Threads die Hooks aus Repos und vom eigenen PC nicht laden. Es landet auch in Claude Code auf deinem PC, tut dort ohne die Variable aber nichts.

Das Licht blitzt lila, wenn Claude in der Cloud um Erlaubnis fragt oder dir eine Auswahl zeigt. Stellt es eine Frage nur im Text, blitzt es grün wie bei „fertig“. Ist dein Nutzungslimit erreicht, leuchtet es einmal kurz rot und wird dann ruhig. Grün kommt etwa 30 Sekunden später, damit kurze Zwischenschritte keine Meldungen verbrauchen. ntfy erlaubt 250 Meldungen am Tag pro IP-Adresse, deshalb wird nur gemeldet, wenn sich etwas ändert. Vermutlich teilen sich viele Cloud-Sitzungen eine Adresse, dann kann ntfy auch früher ablehnen. Abgelehnte Meldungen werden mit immer längeren Pausen nachgeholt (30 Sekunden bis 15 Minuten), solange die Cloud-Sitzung läuft.

Abschalten: das Plugin entfernen, die Einträge in der Cloud löschen und `AGENT_LIGHT_NTFY_TOPIC` in `bridge/.env` leeren.
