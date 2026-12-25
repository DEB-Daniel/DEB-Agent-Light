# Was du brauchst

Kurz: einen PC und Lust. **Anfangen kannst du sofort ohne Hardware**, das Licht gibt es auch als Simulator im Browser. Alles andere kommt Schritt für Schritt.

Legende: **Muss** = ohne geht es nicht · **Empfohlen** = macht es deutlich leichter · **Optional** = nur für Extras.

## Software

| Was | Wofür | Muss? | Kosten |
|---|---|---|---|
| [uv](https://docs.astral.sh/uv/getting-started/installation/) | holt Python und alle Pakete, startet Jupyter und die Bridge | **Muss** | 0 € |
| [Git](https://git-scm.com/downloads) | Fork klonen, Änderungen speichern | Empfohlen (sonst ZIP) | 0 € |
| GitHub-Konto | forken, Fortschritt sehen, Projekt zeigen | Empfohlen | 0 € |
| [VS Code](https://code.visualstudio.com/) mit Python- und Jupyter-Erweiterung | Notebooks und Code bearbeiten | Empfohlen (Jupyter Lab im Browser geht auch) | 0 € |
| Google Chrome oder Microsoft Edge | Firmware im Browser aufs Board spielen (Web Serial) | Muss, wenn du Hardware flashst | 0 € |
| [Claude Code](https://claude.com/claude-code) oder [Gemini CLI](https://github.com/google-gemini/gemini-cli) | damit ein echter Agent das Licht steuert | Optional | Claude: Abo · Gemini CLI: kostenlos |
| [Ollama](https://ollama.com) | lokale KI für Notebook 7 und die Fehleranalyse | Optional | 0 €, 2 bis 5 GB Download |

Betriebssystem: Windows 10/11, macOS oder Linux. Python musst du nicht selbst installieren, das macht uv.

## Hardware und Material

Nur fürs echte Licht. Du brauchst **ein** Board und **ein** Licht.

| Teil | Varianten | Muss? | ungefähr |
|---|---|---|---|
| Board | **ESP32 30-Pin, USB-C** (empfohlen) · Bambu Lab Controller Core (ESP32-C3) · D1 mini (ESP8266, Löten nötig) | **Muss** | 5 bis 10 € |
| Licht | **Grove-Ring mit 20 LEDs** (Standard, kein Löten) · LED-Band WS2812B · eine RGB-LED + 3 × 220 Ω auf dem Steckbrett | **Muss** | 2 bis 12 € |
| USB-C-Kabel | muss **Daten** übertragen, nicht nur laden | **Muss** | meist vorhanden |
| Grove → Dupont-Kabel | verbindet Ring und Board ohne Löten | Muss beim Ring | 1 bis 5 € |
| 3D-Drucker | eigener, in der Schule, im Makerspace oder in der Bibliothek | Optional (Gehäuse) | |
| Filament PLA | schwarz (Sockel, Boden, Kassette) und weiß (Diffusor), Reste reichen meist | Optional (Gehäuse) | ca. 2 € |
| NFC-Sticker NTAG215, Ø 25 mm | Handy dranhalten zeigt die Farben | Optional | 1 € |
| Gummifüße Ø 10 mm | rutschfest | Optional | 1 € |
| Steckbrett und Jumperkabel | für die RGB-LED-Variante | Optional | 3 € |

Die vollständige Einkaufsliste mit Links steht in [Hardware](02_HARDWARE.md).

Kein 3D-Drucker? Frag in der Schule, in einem Makerspace oder in der Stadtbibliothek, viele haben einen. Ohne Gehäuse funktioniert alles genauso.

## Konten und Daten

- Für die Notebooks brauchst du **kein** Konto und keinen API-Schlüssel.
- Die KI in Notebook 7 läuft lokal mit Ollama. Deine Logs verlassen den PC nicht.
- Fürs WLAN gibst du Name und Passwort einmal auf der Flash-Seite ein. Sie landen nur auf deinem Board, nicht im Repo und nicht bei uns. Ohne WLAN geht es auch: Lampe per USB-Kabel am PC.

## Vorwissen

Keins nötig. Wer noch nie programmiert hat, nimmt Stufe 1 (geführt) und schafft das. Wer Python kann, nimmt Stufe 3 und hat trotzdem zu tun.

**Weiter:** [Erste Schritte](01_ERSTE_SCHRITTE.md)
