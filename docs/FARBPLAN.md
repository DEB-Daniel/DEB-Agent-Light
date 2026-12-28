# Farbplan: Was die Lampe sagt

![Farbplan als Folie: je heller, desto wichtiger](farbplan/farbplan.png)

**Je heller, desto wichtiger.** Volle Helligkeit bekommt nur, was dich braucht oder gerade fertig wurde. Rot, Gelb und Grün folgen der Ampel, Lila gehört dem Agenten.

Für die Präsentation: [`farbplan/farbplan.html`](farbplan/farbplan.html) im Browser öffnen, dort bewegen sich die Ringe wie an der Lampe. Als Bild gibt es [`farbplan/farbplan.png`](farbplan/farbplan.png) (16:9).

## Farbe je Zustand

Von oben nach unten nach Wichtigkeit. Gibt es mehrere Zustände gleichzeitig, zeigt der Ring den obersten.

| Licht | Zustand | Farbe | Bildschirm | LED | Muster | Helligkeit |
| :-: | --- | --- | --- | --- | --- | --- |
| <img src="farbplan/agent_waiting.svg" width="90" alt="Lila, blitzt zweimal"> | **Agent wartet auf dich** | Lila | `#8B2BE2` | `#9600FF` | blitzt zweimal, dann Pause | 100 % |
| <img src="farbplan/ci_failed.svg" width="90" alt="Rot, blinkt"> | **Build kaputt** | Rot | `#FF1E1E` | `#FF0000` | blinkt gleichmäßig | 100 % |
| <img src="farbplan/agent_limit.svg" width="90" alt="Rot, einmal kurz"> | **Nutzungslimit erreicht** | Rot | `#FF1E1E` | `#FF0000` | leuchtet einmal kurz, dann aus | 100 % |
| <img src="farbplan/agent_done.svg" width="90" alt="Grün, blitzt einmal"> | **Fertig** (Agent fertig oder Build grün) | Grün | `#00E676` | `#30FF00` | blitzt einmal, dann ruhig | 100 %, dann 30 % |
| <img src="farbplan/ci_running.svg" width="90" alt="Gelb, Lauflicht"> | **Build läuft** | Gelb | `#FFB000` | `#FF8C00` | Lauflicht | 30 % |
| <img src="farbplan/agent_working.svg" width="90" alt="Lila, Lauflicht"> | **Agent arbeitet** | Lila | `#8B2BE2` | `#9600FF` | Lauflicht | 25 % |
| <img src="farbplan/idle.svg" width="90" alt="Blau, steht still"> | **Ruhe** | Blau | `#2F6FD6` | `#0028FF` | steht still | 5 % |
| <img src="farbplan/offline.svg" width="90" alt="Weiß, blinkt"> | **Keine Verbindung** | Weiß | `#FFFFFF` | `#FFFFFF` | blinkt (kein WLAN) oder atmet (PC nicht gefunden) | 30 % |

Grün bleibt nach einer Antwort 8 Sekunden an, nach einem Build 20 Sekunden. Danach zeigt der Ring wieder, was noch läuft. Bricht der Agent mit einem Fehler ab, zählt das als „wartet auf dich“.

Beim Nutzungslimit kannst du nichts tun außer warten. Deshalb leuchtet der Ring nur einmal 2 Sekunden rot und zeigt danach wieder, was sonst läuft, oder Ruhe. Treffen mehrere Sitzungen das Limit, gibt es innerhalb von 30 Minuten trotzdem nur ein Rot. Eine offene Frage blitzt weiter lila. Erkannt wird das Limit bei Claude Code. Codex, Gemini und Antigravity melden es der Lampe nicht eigens.

Nichts leuchtet ewig: Rot verschwindet nach 15 Minuten, „Agent wartet“ nach 2 Stunden. Sonst würde ein alter Fehler alles andere verdecken.

## Regeln aus dem Fach NutzerInnenverhalten

- **Gelerntes nutzen:** Rot, Gelb und Grün kennt fast jeder aus dem Straßenverkehr. Wer die Lampe zum ersten Mal sieht, soll möglichst wenig neu lernen müssen.
- **Sparsam auffallen:** Was ständig auffällt, wird irgendwann übersehen. Deshalb leuchtet laufende Arbeit gedimmt.
- **Farbe nie allein:** Rund 8 % der Männer haben eine Farbsinnstörung, meist Rot-Grün. Jeder Zustand hat deshalb auch ein Muster: Lila blitzt zweimal und macht Pause, Rot blinkt gleichmäßig, Grün wird ruhig. Beim Nutzungslimit leuchtet Rot nur einmal und blinkt nicht.
- **Eine Farbe, eine Bedeutung:** Lila heißt immer „Agent“. Blitzt es hell, wartet er auf dich, als dunkles Lauflicht arbeitet er.

## Warum diese Farben

| Farbe | Gelernte Bedeutung | Bei Agent Light |
| --- | --- | --- |
| Rot | Notfall, sofort handeln (IEC 60073) | Etwas ist fehlgeschlagen |
| Gelb | Ampel: gleich wechselt es | Build läuft, das Ergebnis kommt noch |
| Grün | Normaler Zustand, kein Eingriff nötig (IEC 60073) | Fertig, alles gut |
| Lila | Häufigste Farbe für KI-Funktionen in Software | Der KI-Agent |
| Blau | Wirkt ruhig, bekannt von Standby-Lämpchen | Nichts zu tun |
| Weiß | Neutrale Information (IEC 60073) | Lampe hat keine Verbindung |

Drei Farben weichen bewusst von der Maschinennorm ab:

- **Gelb** heißt dort „Achtung, etwas ist nicht normal“. Hier ist es die Ampelphase: Gleich entscheidet sich, ob der Build grün oder rot wird.
- **Blau** heißt dort „zwingende Handlung“. Bei 5 % ohne Bewegung liest das am Schreibtisch kaum jemand so.
- **Lila** kommt in der Ampellogik nicht vor. Genau deshalb verwechselt man den Agenten nicht mit einem Build. Dass Lila für KI steht, ist ein Trend in der Gestaltung und keine Norm.

Ob Außenstehende die Farben ohne Erklärung verstehen, ist noch nicht getestet. Ein kurzer Test reicht: Fünf Personen sehen jeden Zustand einmal und sagen, was er bedeutet.

## Warum die LED eigene Werte hat

Auf der LED leuchten schon kleine Beimischungen stark und machen die Farbe blass. Deshalb bekommt sie reinere Werte als der Bildschirm:

| Farbe | Bildschirm | LED | Effekt am Ring |
| --- | --- | --- | --- |
| Rot | `#FF1E1E` | `#FF0000` | kein Rosa |
| Grün | `#00E676` | `#30FF00` | kein Blau, etwas Rot gegen den Türkisstich |
| Lila | `#8B2BE2` | `#9600FF` | kein Grünanteil, dadurch satter |

## Farben ändern

Bildschirm, Muster und Helligkeit stehen in [`states.py`](../bridge/agent_light/states.py), die LED-Werte in [`led_colors.h`](../firmware/src/led_colors.h). Danach die Bilder neu bauen und die Tabelle oben anpassen:

```bash
uv run python docs/farbplan/build.py
```

Ein Test ([`test_farbplan.py`](../bridge/tests/test_farbplan.py)) meldet, wenn Plan und Lampe nicht mehr zusammenpassen.

## Quellen

- Daniel Heintz: Kapitel 7, Farben in der Industrie und Technik (Buchtext, Fach NutzerInnenverhalten): Signalfarben, Gewöhnung, Farbsinnstörung
- [VIOX: IEC 60073 Color Code](https://viox.com/iec-60073-color-code-push-button-indicator/): Farben für Leuchtmelder, Herstellerseite und nicht die Norm selbst
- [Shape of AI: Color](https://shapeof.ai/patterns/color): Lila als häufigste Farbe für KI-Funktionen
- Die Bedeutungen von Blau als Ruhe und Gelb als Ampelphase sind Alltagswissen ohne eigene Quelle.
