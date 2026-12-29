# Farben und Schrift

Agent Light sieht aus wie die Lampe selbst: schwarzer Sockel, weißer Diffusor, und Farbe kommt nur vom Licht. Alles, was wir zeigen (Simulator, Projektseite, Flash-Seite, Folien, Videos), nutzt nur die Werte auf dieser Seite. Die Werte selbst stehen in [`tokens.css`](tokens.css).

## Logo

![Logo](logo/logo-dunkel.svg)

Das Zeichen ist der Blick von oben auf die Lampe: ein Ring aus 20 LEDs, 14 davon leuchten lila und laufen im Kreis, in der Mitte steht **DEB** in D-DIN Condensed Bold. Es bleiben immer 20 Punkte, weil der echte Ring 20 LEDs hat. Daneben die Wortmarke AGENT LIGHT in D-DIN Condensed Bold und darunter immer **DIGITAL ENGINEERING · DEB**, damit überall klar ist, woher der Bausatz kommt.

| Datei | Wofür |
| --- | --- |
| [`logo-dunkel.svg`](logo/logo-dunkel.svg), [`logo-hell.svg`](logo/logo-hell.svg) | Logo quer, für dunklen bzw. hellen Grund (Seiten, README, Folien) |
| [`logo-dunkel.png`](logo/logo-dunkel.png), [`logo-hell.png`](logo/logo-hell.png) | dasselbe als Bild für PowerPoint und Videos |
| [`zeichen-dunkel.svg`](logo/zeichen-dunkel.svg), [`zeichen-hell.svg`](logo/zeichen-hell.svg) | nur der Ring mit DEB, z. B. als Profilbild oder Sticker |
| Logo hoch (nur Projektseite, als HTML) | Großer bewegter Ring mit DEB in der Mitte, darunter AGENT LIGHT und DIGITAL ENGINEERING · DEB. Alle anderen Seiten (NFC, Flash, Simulator) haben das Logo quer als Kopf: Ring 40 px, Wortmarke 24 px, Unterzeile 11 px, verlinkt zur Projektseite. |
| [`favicon.svg`](logo/favicon.svg) | Tab-Symbol der Seiten (vereinfacht: Ring mit D, damit es auch in 16 px erkennbar ist) |
| [`social.png`](logo/social.png) | Vorschaubild für GitHub (Settings → Social preview) und Links |

Regeln: flach, ohne Verlauf und Schatten, Lila nur für die Lichter, DEB weiß auf Dunkel und schwarz auf Hell. Einfarbig geht auch (alle Punkte weiß oder schwarz). Auf den Seiten darf der Ring sich bewegen und echte Zustände zeigen, im Logo steht er still. Das Logo kommt nicht vorne auf die Lampe. Die Schrift ist in den SVGs schon in Pfade umgewandelt, sie sehen also auch ohne installierte D-DIN richtig aus.

## Logo der Hochschule

[`hs-esslingen.svg`](logo/hs-esslingen.svg) ist das Original von hs-esslingen.de auf weißem Feld, passend für unsere dunklen Seiten.

- Einmal pro Seite: im DEB-Abschnitt, sonst in der Fußzeile. Mindestens 120 px breit (bei uns 168 px), verlinkt auf hs-esslingen.de.
- Nicht umfärben, nachzeichnen, beschneiden, verzerren oder mit unserem Logo verbinden. Der Rand im SVG ist der Schutzraum.
- Der Hinweis „Ein Projekt aus der Vorlesung …“ bleibt auf derselben Seite, weil Studierende der Absender sind.
- Das Logo gehört der Hochschule Esslingen und fällt nicht unter die Lizenz dieses Repos.

## Grundsatz

- Schwarz und Weiß tragen alles. Lila ist das Licht des Agenten und kommt sparsam dazu.
- Lila bedeutet immer „Agent“. Nichts anderes bekommt Lila.
- Grün, Rot, Gelb und Blau gibt es nur als Licht: auf der Lampe und im LED-Ring des Simulators. Nie als Deko oder Textfarbe.
- Dunkel ist Standard. Hell nehmen wir für Druck und Flyer.
- Keine Verläufe und keine Schatten. Das Leuchten der LED ist das einzige Glühen.

## Bildschirm

| Name | Dunkel | Hell | Wofür |
| --- | --- | --- | --- |
| `--bg` | `#141316` | `#ffffff` | Fläche |
| `--pan` | `#1d1b21` | `#f4f3f6` | Kästen, Konsole |
| `--line` | `#2b2832` | `#e2e0e6` | Haarlinien |
| `--ink` | `#f2f1f4` | `#141316` | Text |
| `--mut` | `#a29fae` | `#5f5b69` | leiser Text |
| `--lila` | `#8B2BE2` | `#8B2BE2` | Knöpfe, Licht (weißer Text darauf) |
| `--l2` | `#b57cf2` | `#8B2BE2` | Lila als Text oder Link |
| `--aus` | `#46424e` | `#d9d6de` | LED aus (Ringpunkte in Logo und Seiten) |

Kontrast geprüft (WCAG AA): Text und leiser Text liegen auf beiden Flächen über 4,5 : 1. Lila als Text ist auf Dunkel `#b57cf2` (6,3 : 1), auf Weiß `#8B2BE2` (5,9 : 1).

## Licht

Die Farben kommen aus [`bridge/agent_light/states.py`](../../bridge/agent_light/states.py) und werden hier nicht geändert. Warum es genau diese sind, steht im [Farbplan](../FARBPLAN.md). Sortiert nach Wichtigkeit, das oberste gewinnt.

| Zustand | Farbe | Muster |
| --- | --- | --- |
| Agent wartet auf dich | Lila `#8B2BE2` | blitzt zweimal, dann Pause |
| Build kaputt | Rot `#FF1E1E` | blinkt gleichmäßig |
| Fertig / Build grün | Grün `#00E676` | einmal blitzen, dann ruhig |
| Build läuft | Gelb `#FFB000` | Lauflicht |
| Agent arbeitet | Lila `#8B2BE2` | Lauflicht, gedimmt |
| Ruhe | Blau `#2F6FD6` | ganz schwach |
| Keine Verbindung | Weiß | blinkt (kein WLAN) oder atmet (Bridge fehlt) |

Farbe und Muster gehören zusammen, damit man die Zustände auch mit Rot-Grün-Schwäche unterscheiden kann.

## Formensprache

Die [NFC-Seite](../site/nfc/index.html) ist das Vorbild, Projektseite, Flash-Seite und Einstellseite folgen ihr. Der Simulator hat dieselben Farben, Zeilen und Knöpfe, darf aber breiter sein, weil Lampe und Zustände nebeneinander stehen.

- Eine Spalte, ruhig, viel Abstand. Breite höchstens 720 px.
- Abschnittstitel klein: D-DIN Bold, 13 px, VERSALIEN, gesperrt, leiser Text.
- Links als Zeilen: Fläche `--pan`, Haarlinie `--line`, Pfeil `›` rechts, Radius 10 px. Der wichtigste Link eines Abschnitts darf lila gefüllt sein (Ausnahme von „Lila nur für den Agenten“, weil Knöpfe sonst nicht auffallen).
- Abstand zwischen Abschnitten 48 px. Ausnahme NFC-Seite: dort muss die Farbübersicht am Handy ohne Scrollen passen.
- Große Titel (D-DIN Condensed Bold, 38 px, VERSALIEN) auf der NFC-Seite für die Abschnitte unter der Farbübersicht. Je Abschnitt ein lila Knopf, die übrigen Links als Zeilen mit Haarlinie.
- Social Media: Markenzeichen groß und einfarbig in `--ink`, nie in den Markenfarben. Zuerst das Konto des Studiengangs (@hse_digital_engineering), danach die Hochschule. Nur Konten verlinken, die auch hs-esslingen.de verlinkt.
- Fußzeile überall gleich: Haarlinie, 13 px, „Ein Projekt aus der Vorlesung NutzerInnenverhalten · Digital Engineering (B.Eng.) · HS Esslingen, Campus Göppingen“.
- Listen und Tabellen mit Haarlinien statt Kästen. Schritte mit großer Nummer in D-DIN Condensed (`01`, `02`).
- Leuchten dürfen nur der LED-Ring (20 Punkte) und die Lampe selbst: gezeichnet im Simulator, gerendert als Clip auf Projektseite und README. Beide zeigen echte Zustände, keine Deko.
- Lampenbilder kommen aus den CAD-Daten und sind als Rendering beschriftet.
- Schaltpläne: Fläche `--bg`, D-DIN, Leitungen in den Lichtfarben, GND in `--aus`.
- Keine Kachel-Raster, keine Icon-Kreise, keine Verläufe, keine Emojis auf Seiten.

## Druck

Gedruckt wird mit Bambu Lab PLA Basic. Die Hex-Werte sind die Angaben aus dem Bambu-Store und gelten auch für Renderings und Videos.

| Teil | Filament | Hex |
| --- | --- | --- |
| Sockel, Boden, Kassetten | Black 10101 | `#000000` |
| Diffusor, Einlagen (Typenschild, NFC-Logo) | Jade White 10100 | `#ffffff` |

## Schrift

Wir nutzen nur D-DIN (frei, SIL Open Font License, Dateien in [`docs/site/fonts`](../site/fonts)). Die Schrift ist von der DIN 1451 abgeleitet, also der Schrift von Verkehrsschildern und technischen Zeichnungen, und passt deshalb gut zu Digital Engineering. Dieselbe Schrift steht auch auf dem Typenschild der Lampe.

| Rolle | Schrift | Hinweis |
| --- | --- | --- |
| Titel | D-DIN Condensed Bold | VERSALIEN, leicht gesperrt |
| Überschrift | D-DIN Bold | |
| Text | D-DIN Regular | mindestens 14 px |
| Code, Konsole | Systemschrift mit fester Breite | `ui-monospace` |

Ohne D-DIN (z. B. Office) nehmen wir Arial.
