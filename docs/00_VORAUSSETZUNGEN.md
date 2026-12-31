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
| [Claude Code](https://claude.com/claude-code), [Codex](https://developers.openai.com/codex/cli) (ChatGPT) oder [Antigravity](https://antigravity.google) (Gemini) | damit ein echter Agent das Licht steuert | Optional | Claude und ChatGPT: Abo · Antigravity: kostenlos |
| [Ollama](https://ollama.com) | lokale KI für Notebook 7 und die Fehleranalyse | Optional | 0 €, 2 bis 5 GB Download |

Betriebssystem: egal, Windows 10/11, macOS oder Linux. Start, KI-Tools, Notebooks und Firmware-Build prüft GitHub automatisch auf allen drei. Die echte Lampe am USB-Kabel haben wir bisher nur unter Windows ausprobiert. Python musst du nicht selbst installieren, das macht uv.

## Hardware und Material

Nur fürs echte Licht. Du brauchst **ein** Board und **ein** Licht.

| Teil | Varianten | Muss? | ungefähr |
|---|---|---|---|
| Board | **ESP32 30-Pin, USB-C** (empfohlen) · ESP32-C3 (z. B. Bambu Lab Controller Core oder SuperMini) · D1 mini (ESP8266, Löten nötig) | **Muss** | 5 bis 10 € |
| Licht | **Grove-Ring mit 20 LEDs** (Standard, kein Löten) · LED-Band WS2812B (meist Kabel anlöten) · eine RGB-LED + 3 × 220 Ω auf dem Steckbrett | **Muss** | 2 bis 12 € |
| USB-C-Kabel | muss **Daten** übertragen, nicht nur laden | **Muss** | meist vorhanden |
| Grove → Dupont-Kabel | verbindet Ring und Board ohne Löten | Muss beim Ring | 1 bis 5 € |
| 3D-Drucker | eigener, in der Schule, im Makerspace oder in der Bibliothek | Optional (Gehäuse) | |
| Filament PLA | schwarz (Sockel, Boden, Kassette) und weiß (Diffusor), Reste reichen meist | Optional (Gehäuse) | ca. 2 € |
| NFC-Sticker NTAG215, Ø 25 mm | Handy dranhalten zeigt die Farben | Optional | 1 € |
| Gummifüße Ø 10 mm | rutschfest | Optional | 1 € |
| Steckbrett und Jumperkabel | für die RGB-LED-Variante | Optional | 3 € |

### Einkaufsliste mit Links

Gebaut und getestet haben wir die Lampe mit **Board A und dem Grove-Ring**, damit bist du auf der sicheren Seite. Board B und C sind auf echter Hardware noch nicht getestet. Andere Händler gehen genauso, achte nur auf die letzte Spalte.

| Teil | Anzahl | Amazon | Sonst | Achte auf |
|---|---|---|---|---|
| **Board A (empfohlen):** ESP32 30-Pin, USB-C | 1 | [ESP32 USB-C](https://www.amazon.de/dp/B0DB8CYQBS) | | ESP-WROOM-32, CH340C. Kein 38-Pin-Board, das passt nicht in die Kassette |
| **Board B:** Bambu Lab Multi-Function Controller Core (ESP32-C3) | 1 | | [Bambu Store](https://eu.store.bambulab.com/de/products/multi-function-controller-core-1pcs) | Stifte im 2,0-mm-Raster, normale Dupont-Kabel passen nicht nebeneinander |
| **Board C:** D1 mini ESP8266, USB-C | 1 | [AZDelivery D1 Mini V4](https://www.amazon.de/-/en/AZDelivery-D1-Mini-Connection-Compatible/dp/B0D8WHG48C) | [BerryBase](https://www.berrybase.de/en/d1-mini-esp8266-development-board-usb-c) | Stiftleisten müssen gelötet werden, lange Stifte auf die Seite mit dem silbernen Modul |
| Seeed Grove RGB LED Ring, 20× WS2813 Mini | 1 | | [BerryBase](https://www.berrybase.de/en/seeed-grove-rgb-led-ring-20x-ws2813) | Grove-Kabel liegt bei |
| *alternativ zum Ring:* LED-Band WS2812B, 60 LED/m, 10 mm breit | 1 m | [BTF-Lighting IP30](https://www.amazon.de/BTF-LIGHTING-WS2812B-adressierbare-Streifen-NichtWasserdicht/dp/B01CDTED80) | | für den Band-Träger, 10 LEDs abschneiden (dichtere Bänder: LEDs zählen und als `led_anzahl` eintragen). Hat dein Stück keine Kabel, musst du sie anlöten |
| Adapterkabel Grove → 4× Dupont-Buchse | 1 (5er-Pack) | [Seeed 5er-Pack](https://www.amazon.de/Bluetooth-Grove-4-polige-Buchse-Konvertierungskabel/dp/B01AD62W56) | [BerryBase](https://www.berrybase.de/seeed-grove-adapterkabel-4-pin-dupont-female-4-pin-grove-stecker-5er-pack) | verbindet Ring und Board ohne Löten |
| USB-C-Kabel | 1 | hast du wahrscheinlich | | muss **Daten** übertragen, nicht nur laden |
| *optional:* NFC-Sticker NTAG215, Ø 25 mm | 1 | [11er-Pack](https://amazon.de/NFC-Tag-NFC-Tag-Aufkleber-Speicher-kompatibel-NFC-Telefonen/dp/B07Q3763MT) | [BerryBase](https://www.berrybase.de/en/rfid/nfc-tags-ntag215-25mm-selbstklebend-weiss-10-stueck?c=88) | klebt innen an der Sockelwand |
| Gummifüße, rund, selbstklebend, Ø 10 × 3 mm | 4 | [Delock 50er-Pack](https://www.amazon.de/Delock-Gummif%C3%BC%C3%9Fe-selbstklebend-St%C3%BCck-schwarz/dp/B084K36TCJ) | | statt gedruckter TPU-Füße, passen in die Mulden im Boden |

**Minimal-Variante ohne Gehäuse:** RGB-LED mit gemeinsamer Kathode, 3 Widerstände 220 Ω, Steckbrett und Jumperkabel.

Links und Preise können sich ändern. Ist ein Link kaputt, sag es uns in einem Issue.

Kein 3D-Drucker? Frag in der Schule, in einem Makerspace oder in der Stadtbibliothek, viele haben einen. Ohne Gehäuse funktioniert alles genauso.

## Konten und Daten

- Für die Notebooks brauchst du **kein** Konto und keinen API-Schlüssel.
- Die KI in Notebook 7 läuft lokal mit Ollama. Deine Logs verlassen den PC nicht.
- Fürs WLAN gibst du Name und Passwort einmal auf der Flash-Seite ein. Sie landen nur auf deinem Board, nicht im Repo und nicht bei uns. Ohne WLAN geht es auch: Lampe per USB-Kabel am PC.

## Vorwissen

Keins nötig. Wer noch nie programmiert hat, nimmt Stufe 1 (einfach) und schafft das. Wer Python kann, nimmt Stufe 3 und hat trotzdem zu tun.

**Weiter:** [Erste Schritte](01_ERSTE_SCHRITTE.md)
