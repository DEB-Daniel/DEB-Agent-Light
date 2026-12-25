# Hardware: das echte Licht bauen

Alle Notebooks funktionieren ohne Hardware. Wenn du das Licht wirklich auf dem Tisch haben willst, kommt hier der Weg in fünf Schritten. Rechne mit einem Abend, plus Lieferzeit.

## 1. Teile aussuchen

Der Bausatz ist modular: **ein Board** plus **ein Licht**, optional ein gedrucktes Gehäuse. Hast du schon etwas zu Hause, nimm das.

| Teil | Empfehlung | Alternativen |
|---|---|---|
| Board | **ESP32 30-Pin mit USB-C** (ESP-WROOM-32, CH340C) | Bambu Lab Controller Core (ESP32-C3) · D1 mini (ESP8266, Stiftleisten löten) |
| Licht | **Seeed Grove RGB LED Ring, 20× WS2813 Mini** | LED-Band WS2812B (10 LEDs) · eine RGB-LED mit gemeinsamer Kathode + 3 × 220 Ω auf dem Steckbrett |
| Kabel | Grove → 4× Dupont-Buchse, USB-C-Kabel **mit Datenleitung** | Jumperkabel |
| Gehäuse | 3D-Druck in PLA: Sockel + Kassette schwarz, Diffusor weiß | ohne Gehäuse |
| Extras | NFC-Sticker NTAG215 (Ø 25 mm), 4 Gummifüße Ø 10 mm | |

Die Einkaufsliste mit Shop-Links pflegen wir an einer Stelle: [Bau-Anleitung der fertigen Lösung, Abschnitt Hardware](https://github.com/DEB-Daniel/agent-tower/blob/main/docs/ANLEITUNG.md#4-hardware).

> Warum gerade diese Teile? Der Ring braucht keinen Lötkolben und regelt den Strom in jeder LED selbst. Das ESP32-Board hat WLAN und USB-C. Wie viel Strom das alles zieht und ob USB reicht, rechnest du in [Notebook 2](../notebooks/2-normal/02_strom_und_led.ipynb) selbst aus.

## 2. Gehäuse drucken (optional)

Das Gehäuse besteht aus Sockel, Boden mit Bajonett, einer Kassette pro Board und dem Diffusor mit Gewinde. Der Diffusor wird mit 2 Wänden und 0 % Füllung gedruckt, damit das Licht weich durchscheint.

Die Druckdateien bekommst du über die [fertige Lösung](https://github.com/DEB-Daniel/agent-tower). Ohne Drucker: Ring und Board einfach auf den Tisch legen, ein Blatt Papier darüber wirkt schon als Diffusor.

## 3. Verkabeln

**LED-Ring** (Standard): Das Grove-Kabel hat vier Adern. Rot an **5 V** (beim ESP32 heißt der Pin `VIN`), Schwarz an **GND**, Gelb (Daten) an den Daten-Pin deines Boards, Weiß bleibt frei.

| Board | Daten-Pin |
|---|---|
| ESP32 30-Pin | GPIO 4 (D4) |
| ESP32-C3 | GPIO 7 |
| D1 mini (ESP8266) | D2 (GPIO 4) |

Achte auf **DIN** (Daten rein), nicht DOUT. Schaltpläne für Ring und einzelne RGB-LED: [`docs/img/`](img/).

**Eine RGB-LED** (Minimal-Variante): längstes Bein an GND, die drei anderen je über 220 Ω an drei Pins. Warum Grün und Blau dann dunkler wirken als Rot, findest du in Notebook 2 heraus.

Pins weichen ab? Die aktuelle Belegung steht immer in [`firmware/src/config.example.h`](../firmware/src/config.example.h).

## 4. Firmware aufspielen

**Am einfachsten: im Browser.** Öffne die [Flash-Seite](https://deb-daniel.github.io/agent-tower/flash/) in Chrome oder Edge, steck das Board per USB an, wähle deine Variante und klick auf „Auf das Board spielen“. Keine Installation nötig.

**Selbst bauen** (wenn du die Firmware ändern willst, zum Beispiel für die offene Aufgabe): [PlatformIO](https://platformio.org/install/cli) installieren, dann

```bash
cd firmware
pio run -e esp32 -t upload      # ESP32 30-Pin mit 20er-Ring
```

Andere Boards: `-e esp32c3` oder `-e esp8266`. Einzelne RGB-LED: in `platformio.ini` die Zeile `-DLED_RGB` einkommentieren.

## Dein Bausatz einstellen

Weil der Bausatz modular ist, stellst du in der Firmware ein, was du verbaut hast. Mit der Flash-Seite wählst du nur die Variante aus. Baust du selbst, gibt es diese Stellen:

| Was | Wo | Beispiel |
|---|---|---|
| Mikrocontroller | Umgebung in `firmware/platformio.ini` | `pio run -e esp32` · `-e esp32c3` · `-e esp8266` |
| Lichtart | `build_flags` in `platformio.ini` | Ring oder Band ist Standard, `-DLED_RGB` für die einzelne RGB-LED |
| Anzahl LEDs | `build_flags` | `-DLED_COUNT=20` (Ring), `-DLED_COUNT=10` (Band) |
| Pins | `firmware/src/config.h` (Kopie von `config.example.h`) | `#define PIN_STRIP 4` · `PIN_R`, `PIN_G`, `PIN_B` |
| RGB-LED mit gemeinsamer Anode | `config.h` | `#define RGB_COMMON_ANODE 1` |
| Stromgrenze | `build_flags` | `-DLED_MAX_MA=400` für einen schwachen USB-Anschluss |

Die Namen können sich mit neuen Firmware-Versionen ändern. Maßgeblich ist immer, was in `platformio.ini` und `config.example.h` steht, beide sind kommentiert.

## 5. Mit dem PC verbinden

Das Licht zeigt nur an. Was es zeigt, entscheidet die **Bridge**, ein kleines Programm auf deinem PC (`start.bat` bzw. `sh start.sh`). Es gibt zwei Wege, wie die beiden sich finden:

**A) Per USB-Kabel** (am einfachsten): Lampe am PC lassen, Bridge starten. Nach ein paar Sekunden findet die Bridge die Lampe selbst. Kein WLAN, kein Passwort. Solange die Bridge läuft, ist der USB-Anschluss belegt, zum Neu-Flashen also kurz beenden.

**B) Per WLAN** (Lampe steht woanders, z. B. an einem USB-Netzteil):
1. Nach dem Flashen fragt die Flash-Seite nach **WLAN-Name und Passwort**. Die landen nur auf deinem Board. Der ESP kann nur 2,4-GHz-WLAN.
2. Bridge am PC starten. PC und Lampe müssen im selben WLAN sein.
3. Im Simulator (http://localhost:8787) erscheint „Neues Gerät“. Auf **Erlauben** klicken, fertig. Ab dann erkennen sich beide wieder.

Was das Licht dir ohne Verbindung sagt: **blinkt weiß** = kein WLAN, **atmet weiß** = WLAN ok, aber keine Bridge gefunden.

Hakt es? [Probleme und Lösungen](04_PROBLEME.md)

## 6. Lichtsprache am Handy

Klebst du einen NFC-Sticker innen an die Sockelwand und beschreibst ihn mit einer App wie „NFC Tools“ mit dem Link [https://deb-daniel.github.io/agent-tower/nfc/](https://deb-daniel.github.io/agent-tower/nfc/), zeigt dein Handy beim Dranhalten, was welche Farbe bedeutet.
