# Gehäuse zum Drucken

Alle Teile des Gehäuses, selbst in Autodesk Fusion gezeichnet: **3MF zum Drucken**, **STEP zum Weiterbauen** in jedem CAD-Programm.

<img src="../docs/img/zeichnung.webp" width="720" alt="Technische Zeichnung: Schnitt durch das Gehäuse, 86,2 mm breit und 74,6 mm hoch, daneben die Ansicht von außen.">

## Was du für eine Lampe brauchst

Sockel, Diffusor, Boden und **eine** Kassette, passend zu deinem Board.

| Teil | Drucken | Bearbeiten | Material | Zeit, geschätzt | Wofür |
|---|---|---|---|---|---|
| **Sockel** | [3MF](druck/01_Sockel.3mf) | [STEP](step/01_Sockel.step) | PLA schwarz, Schrift weiß | 2 h 45 min | trägt Ring und Diffusor |
| **Diffusor** | [3MF](druck/02_Diffusor.3mf) | [STEP](step/02_Diffusor.step) | PLA weiß | 1,5 bis 2 h | macht das Licht weich |
| **Boden** | [3MF](druck/03_Boden.3mf) | [STEP](step/03_Boden.step) | PLA schwarz, Schrift weiß | 1 h 15 min | Bajonett, hält die Kassette |
| **Kassette ESP32** (30-Pin) | [3MF](druck/04_Kassette_ESP32.3mf) | [STEP](step/04_Kassette_ESP32.step) | PLA schwarz, Schrift weiß | 40 min | das Board klickt hinein und lässt sich tauschen |
| Kassette ESP32-C3 (nur Bambu Lab Controller Core, nicht SuperMini) | [3MF](druck/05_Kassette_ESP32-C3.3mf) | [STEP](step/05_Kassette_ESP32-C3.step) | wie oben | 40 min | wie oben |
| Kassette ESP8266 (D1 mini) | [3MF](druck/06_Kassette_ESP8266.3mf) | [STEP](step/06_Kassette_ESP8266.step) | wie oben | 40 min | wie oben |

Zusammen sind das ungefähr 6 bis 7 Stunden Druckzeit. Die genaue Zeit zeigt dir dein Slicer.

> Druck Sockel, Diffusor und Boden aus demselben Stand (28./29.12.2026), sie sind aufeinander abgestimmt. Diese Fassung ist gedruckt: Die Teile passen zusammen, und der Boden klickt sauber ein. Nur die Kassette für den ESP32 haben wir danach noch einmal geändert (29.12.2026, das Board sitzt seitlich enger), diese Änderung ist noch nicht probegedruckt.

**Nur, wenn du willst:**

| Teil | Drucken | Bearbeiten | Wofür |
|---|---|---|---|
| Fugenring | [3MF](druck/07_Fugenring.3mf) | [STEP](step/07_Fugenring.step) | füllt die Fuge zwischen Sockel und Diffusor, falls sie dich stört |
| Gummifüße (TPU) | [3MF](druck/08_Gummifuesse.3mf) | [STEP](step/08_Gummifuesse.step) | gegen Rutschen, gekaufte Klebefüße (Ø 10 × 3 mm) gehen auch |
| LED-Band-Träger | [3MF](druck/09_LED-Band-Traeger.3mf) | [STEP](step/09_LED-Band-Traeger.step) | ersetzt den LED-Ring: rastet im Sockel ein, mit Platz für ein Band (bis 12 mm breit, ohne Silikonhülle) außen und eins innen. [So schließt du es an](../docs/02_HARDWARE.md#3-verkabeln) |

## So druckst du

- **Ausrichtung:** Dreh die Teile im Slicer so: Diffusor mit der Decke auf die Platte, Boden mit der Schrift auf die Platte.
- **Diffusor:** 2 Wände, **0 % Füllung**, sonst siehst du das Füllmuster im Licht. Stützen an, „Nur auf Druckplatte“ **aus**: Sie stehen innen unter dem Absatz und lassen sich herausbrechen.
- **LED-Band-Träger:** Er liegt in der Datei schon richtig, der glatte Rand auf der Platte und die Rastfüße nach oben. So braucht er keine Stützen. Diese Fassung vom 29.12.2026 ist probegedruckt und rastet im Sockel ein.
- **Schrift und Logo** sind eigene Körper. Mit zwei Farben druckst du sie weiß, mit nur einer Farbe lässt du alles schwarz.
- **Drucker:** Das größte Teil misst 86 × 86 mm. Das passt auf jeden üblichen Drucker.

## Etwas ändern

Öffne die STEP-Datei zum Beispiel in Fusion (für Privatleute und Studierende kostenlos), FreeCAD oder Onshape. Ideen: eine Kassette für dein eigenes Board, ein Platz für den [Summer](../docs/02_HARDWARE.md#extra-summer) oder eine andere Schrift auf dem Sockel.

Wie du alles verkabelst: [Hardware-Anleitung](../docs/02_HARDWARE.md). Wie du es zusammenbaust: [Schritt 7](../docs/02_HARDWARE.md#7-ins-gehäuse-einbauen).
