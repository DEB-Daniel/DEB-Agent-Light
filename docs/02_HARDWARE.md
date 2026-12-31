# Hardware: das echte Licht bauen

Alle Notebooks funktionieren ohne Hardware. Wenn du das Licht wirklich auf dem Tisch haben willst, kommt hier der Weg in sieben Schritten. Rechne mit einem Abend, plus Lieferzeit.

## 1. Teile aussuchen

Der Bausatz ist modular: **ein Board** plus **ein Licht**, optional ein gedrucktes Gehäuse. Hast du schon etwas zu Hause, nimm das.

| Teil | Empfehlung | Alternativen |
|---|---|---|
| Board | **ESP32 30-Pin mit USB-C** (ESP-WROOM-32, CH340C) | ESP32-C3 (Bambu Lab Controller Core, SuperMini) · D1 mini (ESP8266, Stiftleisten löten) |
| Licht | **Seeed Grove RGB LED Ring, 20× WS2813 Mini** | LED-Band WS2812B (so viele LEDs, wie du abschneidest) · eine RGB-LED mit gemeinsamer Kathode + 3 × 220 Ω auf dem Steckbrett |
| Kabel | Grove → 4× Dupont-Buchse, USB-C-Kabel **mit Datenleitung** | Jumperkabel |
| Gehäuse | 3D-Druck in PLA: Sockel + Kassette schwarz, Diffusor weiß | ohne Gehäuse |
| Extras | NFC-Sticker NTAG215 (Ø 25 mm), 4 Gummifüße Ø 10 mm | |

Die Einkaufsliste mit Shop-Links steht in [Was du brauchst](00_VORAUSSETZUNGEN.md#einkaufsliste-mit-links).

**Unser Tipp für den Anfang:** ESP32 30-Pin mit Grove-Ring. Diese Kombination leuchtet bei uns mit genau dieser Software. Für ESP32-C3 und D1 mini baut die Firmware, auf echter Hardware haben wir sie dort noch nicht getestet. Vor dem Kauf gut zu wissen:

- **Bambu Lab Controller Core:** Die Stifte stehen enger als üblich (2,0 statt 2,54 mm). Normale Dupont-Buchsen passen dort nicht nebeneinander, du brauchst Kabel für das 2,0-mm-Raster. Welcher Stift welcher GPIO ist, steht in den Unterlagen von Bambu Lab.
- **SuperMini:** Die Firmware passt, eine Kassette dafür gibt es noch nicht. Unsere C3-Kassette ist für das Bambu-Board.
- **D1 mini:** Löte die Stiftleisten so ein, dass die langen Stifte auf der Seite mit dem silbernen WLAN-Modul herausschauen. Andersherum passt das Board nicht in die Kassette.

> Warum gerade diese Teile? Der Ring braucht keinen Lötkolben und regelt den Strom in jeder LED selbst. Das ESP32-Board hat WLAN und USB-C. Wie viel Strom das alles zieht und ob USB reicht, rechnest du in [Notebook 2](../notebooks/1-einfach/02_strom_und_led.ipynb) selbst aus.

## 2. Gehäuse drucken (optional)

Das Gehäuse besteht aus Sockel, Boden mit Bajonett, einer Kassette pro Board und dem Diffusor mit Gewinde. Der Diffusor wird mit 2 Wänden und 0 % Füllung gedruckt, damit das Licht weich durchscheint.

<img src="img/kassettentausch.webp" width="720" alt="Drei Kassetten für ESP32, ESP32-C3 und ESP8266. Die mit dem ESP32-C3 wird gerade in den Boden gesetzt.">

Druckdateien (3MF), CAD-Dateien (STEP), Einstellungen und Druckzeiten findest du im Ordner [`gehaeuse/`](../gehaeuse/). Ohne Drucker: Ring und Board einfach auf den Tisch legen, ein Blatt Papier darüber wirkt schon als Diffusor.

## 3. Verkabeln

**LED-Ring** (Standard): Das Grove-Kabel hat vier Adern. Rot an **5 V** (beim ESP32 heißt der Pin `VIN`, beim ESP32-C3 und D1 mini `5V`), Schwarz an **GND**, Gelb (Daten) an den Daten-Pin deines Boards, Weiß bleibt frei.

| Board | Daten-Pin (Standard) |
|---|---|
| ESP32 30-Pin | GPIO 4 (D4) |
| ESP32-C3 | GPIO 7 |
| D1 mini (ESP8266) | D2 (GPIO 4) |

Achte auf **DIN** (Daten rein), nicht DOUT. So sieht es fertig aus:

![Schaltplan LED-Ring](img/schaltplan-streifen.svg)

**LED-Band:** im Prinzip wie der Ring. Richte dich nach der Beschriftung auf dem Band, nicht nach der Reihenfolge: 5 V an 5 V, GND an GND, DIN an den Daten-Pin. Die Pfeile zeigen, wo die Daten hinfließen, angeschlossen wird also am Anfang, dort, wo die Pfeile wegzeigen. Hat dein Stück keine Kabel, musst du sie anlöten.

<img src="img/licht_tausch.webp" width="720" alt="Der LED-Ring kommt aus dem Sockel, der Träger mit dem LED-Band rastet an derselben Stelle ein und leuchtet lila.">

Im Gehäuse sitzt das Band auf dem [Band-Träger](../gehaeuse/). Er rastet im Sockel ein, genau dort, wo sonst der Ring liegt.

**Zwei LED-Bänder** (innen und außen am [Band-Träger](../gehaeuse/), für mehr Licht): Schließ beide gleich an, also beide an 5 V, GND und **denselben** Daten-Pin. Sie zeigen dann dasselbe Bild. Wie viele LEDs passen, hängt vom Band ab:

| Band | außen | innen | `led_anzahl` |
|---|---|---|---|
| 60 LEDs pro Meter | 10 | 10 | `auto` oder `10` |
| dicht bestückt, LED an LED (unser Band) | 24 | etwa 22 | zählen, z. B. `24` |

Die Regel dahinter: Zähl die LEDs am längeren Band und trag diese Zahl ein. Das kürzere Band zeigt dann einfach die ersten LEDs. Setz das innere Band kopfüber ein, dann läuft das Licht in dieselbe Richtung. Die Firmware weiß nichts vom zweiten Band, darum musst du die Strombremse halbieren: `strom_ma = 350` beim ESP32 DevKit, `strom_ma = 175` bei ESP32-C3, D1 mini und immer an USB 2.0 oder einem Hub.

**Eine RGB-LED** (Minimal-Variante): längstes Bein an GND, die drei anderen je über 220 Ω an drei Pins (Standard siehe unten). Warum Grün und Blau dann dunkler wirken als Rot, findest du in Notebook 2 heraus.

![Schaltplan RGB-LED](img/schaltplan-rgb-led.svg)

Du nimmst andere Pins? Kein Problem, das stellst du im nächsten Schritt ein.

## 4. Deine Lampe einstellen

Weil der Bausatz modular ist, sagst du der Firmware, was du gebaut hast. Das passiert an **einer** Stelle: in der Datei [`firmware/lampe.ini`](../firmware/lampe.ini). Öffne sie in VS Code, jede Zeile ist dort erklärt.

| Zeile | Was | Mögliche Werte |
|---|---|---|
| `board` | dein Mikrocontroller | `esp32` · `esp32c3` · `esp8266` |
| `licht` | was leuchtet | `ring` · `band` · `rgb` |
| `led_anzahl` | wie viele LEDs (Ring und Band) | Zahl, z. B. `20` für den Grove-Ring. `auto` = 20 beim Ring, 10 beim Band. Sitzen die LEDs auf deinem Band dichter, zähl sie |
| `pin_daten` | GPIO der Datenleitung (Ring und Band) | Zahl oder `auto` (Tabelle oben) |
| `farbfolge` | Reihenfolge der Farben | `GRB` (fast immer) · `RGB`, wenn Rot und Grün vertauscht sind |
| `helligkeit` | hellste Stufe | `1` bis `255` oder `auto` |
| `strom_ma` | Strombremse in Milliampere | `auto` = 700 beim ESP32 DevKit (passt zu USB 3 mit 900 mA), 350 bei ESP32-C3 und D1 mini · `350` auch beim ESP32 an USB 2.0 oder einem Hub |
| `pin_rot`, `pin_gruen`, `pin_blau` | GPIOs der RGB-LED | Zahlen oder `auto` |
| `langes_bein` | woran das längste Bein der RGB-LED hängt | `minus` (an GND) · `plus` (an 3,3 V) |

`auto` heißt: passender Standardwert für dein Board. Im Zweifel einfach so lassen. Ein Beispiel für ein Band mit 12 LEDs am ESP32-C3:

```ini
[lampe]
board = esp32c3
licht = band
led_anzahl = 12
```

Warum gerade 350 mA für USB 2.0? Das rechnest du in [Notebook 2](../notebooks/1-einfach/02_strom_und_led.ipynb) selbst aus.

## 5. Firmware aufspielen

**Am einfachsten: im Browser.** Öffne die [Flash-Seite](https://deb-daniel.github.io/DEB-Agent-Light/flash/) in Chrome oder Edge, steck das Board per USB an, wähle deine Variante und klick auf „Auf den Mikrocontroller spielen“. Keine Installation nötig. Es gibt fertige Varianten für den Ring mit 20 LEDs und für die einzelne RGB-LED an den Standard-Pins (die RGB-Variante ist noch nicht auf echter Hardware getestet). Hast du ein LED-Band oder etwas in `lampe.ini` geändert, nimm den zweiten Weg.

**Selbst bauen** (mit deiner `lampe.ini`, und für die Abschlussaufgabe): Im Hauptordner deines Forks einmal

```bash
cd firmware
uvx platformio run -t upload
```

`uvx` holt PlatformIO beim ersten Mal selbst (dauert ein paar Minuten), danach geht es schnell. Das Board und alles andere liest PlatformIO aus `lampe.ini`. Passt ein Pin nicht zum Board, bricht der Build mit einer verständlichen Meldung ab.

**WLAN beim Selbstbauen:** Lass die WLAN-Zeilen leer, dann trägst du das WLAN nach dem Aufspielen im Browser ein: Flash-Seite öffnen, Board verbinden, sie erkennt die Agent-Light-Firmware und bietet an, nur das WLAN einzurichten. Oder du kopierst `firmware/src/config.example.h` nach `config.h` und trägst Name und Passwort dort ein. `config.h` lädt Git nie mit hoch, dein Passwort bleibt also auf deinem PC.

## 6. Mit dem PC verbinden

Das Licht zeigt nur an. Was es zeigt, entscheidet die **Bridge**, ein kleines Programm auf deinem PC (`start.bat` bzw. `sh start.sh`). Es gibt zwei Wege, wie die beiden sich finden:

**A) Per USB-Kabel** (am einfachsten): Lampe am PC lassen, Bridge starten. Nach ein paar Sekunden findet die Bridge die Lampe selbst. Kein WLAN, kein Passwort. Solange die Bridge läuft, ist der USB-Anschluss belegt, zum Neu-Flashen also kurz beenden.

**B) Per WLAN** (Lampe steht woanders, z. B. an einem USB-Netzteil):
1. Nach dem Aufspielen fragt die Flash-Seite nach **WLAN-Name und Passwort**. Die landen nur auf deinem Board. Der ESP kann nur 2,4-GHz-WLAN.
2. Bridge am PC starten. PC und Lampe müssen im selben WLAN sein.
3. Im Simulator (http://127.0.0.1:8787) erscheint „Neue Lampe … möchte sich verbinden“. Auf **Erlauben** klicken, fertig. Ab dann erkennen sich beide wieder.

Was das Licht dir ohne Verbindung sagt: **blinkt weiß** = kein WLAN, **atmet weiß** = WLAN ok, aber keine Bridge gefunden.

## 7. Ins Gehäuse einbauen

Erst wenn auf dem Tisch alles leuchtet, kommt es ins Gehäuse. Du brauchst kein Werkzeug und keine Schrauben. Zieh vorher das USB-Kabel ab.

<img src="img/explosion.webp" width="720" alt="Die Lampe in Einzelteilen, von oben: Diffusor, LED-Ring, Sockel, Kassette mit dem Mikrocontroller, Boden.">

1. **Board in die Kassette:** Stifte nach oben, die Seite ohne USB-Buchse zuerst. Schieb es flach hinein, bis es vorne einrastet.
2. **Kassette in den Boden:** Leg sie mit der USB-Buchse zur offenen Stelle im Rand auf und schieb sie nach hinten bis zum Klick.
3. **Ring in den Sockel:** von oben einlegen, LEDs nach oben. Er passt nur in einer Richtung, denn die weiße Buchse muss durch die Öffnung.
4. **Kabel verbinden:** das Grove-Kabel von unten in die Buchse am Ring, die anderen Enden wie in [Schritt 3](#3-verkabeln) auf die Stifte.
5. **Sockel auf den Boden:** Leg das Kabel locker hinein, damit es nirgends klemmt. Der Boden geht nur in einer Stellung hinein. Dann drehen, bis es klickt.
6. **Diffusor aufschrauben:** knapp eine halbe Umdrehung, bis er leicht einrastet. „DEB“ steht dann richtig herum, wenn du von vorne auf „AGENT LIGHT“ schaust. Der USB-Anschluss ist hinten.

Beim LED-Band kommt in Schritt 3 der Band-Träger statt des Rings in den Sockel, bis beide Haken einrasten. Willst du ein Teil tauschen, geht alles genauso wieder auseinander. Wie die Teile ineinandergreifen, zeigt der 20-Sekunden-Film „So ist die Lampe gebaut“ auf der [Projektseite](https://deb-daniel.github.io/DEB-Agent-Light/).

Hakt es? [Probleme und Lösungen](04_PROBLEME.md)

## Extra: Lichtsprache am Handy

Klebst du einen NFC-Sticker innen an die Sockelwand und beschreibst ihn mit einer App wie „NFC Tools“ mit dem Link [https://deb-daniel.github.io/DEB-Agent-Light/nfc/](https://deb-daniel.github.io/DEB-Agent-Light/nfc/), zeigt dein Handy beim Dranhalten, was welche Farbe bedeutet.

## Extra: Summer

Für die Zusatzaufgabe in [Notebook 8](../notebooks/1-einfach/08_dein_projekt.ipynb): Die Lampe kann auch piepsen. Du brauchst einen **passiven Piezo-Summer**, zum Beispiel das Modul KY-006 (3,3 bis 5 V). Passiv heißt, dass die Firmware die Tonhöhe bestimmt. Ein aktiver Summer kann nur seinen eigenen Ton.

| Board | Pin für den Summer |
|---|---|
| ESP32 30-Pin | GPIO 23 (D23) |
| ESP32-C3 | GPIO 10 |
| D1 mini (ESP8266) | D1 (GPIO 5) |

1. **Anschließen** (Lampe vorher vom USB trennen): Signal (`S`) an den Pin aus der Tabelle, `-` an **GND**. Der mittlere Anschluss bleibt frei. Die Pins sind in der Standard-Verkabelung unbenutzt. Ist deiner belegt oder nicht herausgeführt, trag in `firmware/src/hardware.h` bei `PIN_BUZZER` einen anderen freien ein.
2. **Einschalten:** In `firmware/platformio.ini` unter `build_flags =` die Zeile `  -DUSE_BUZZER=1` ergänzen (gleich eingerückt wie die anderen).
3. **Aufspielen:** selbst bauen wie in [Schritt 5](#5-firmware-aufspielen). Die fertige Firmware der Flash-Seite hat keinen Ton.

Ein Lautsprecher geht auch, aber nicht direkt am Pin: Er zieht zu viel Strom und braucht ein kleines Verstärker-Modul dazwischen. Der Summer hat noch keinen festen Platz im Gehäuse. Gebaut haben wir die Firmware damit für alle drei Boards, auf echter Hardware ist sie noch nicht getestet.

Mehr Extras, etwa Helligkeit und Nachtmodus am Handy oder die KI-Fehleranalyse in der Bridge: [Extras](06_EXTRAS.md).
