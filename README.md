<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/brand/logo/logo-dunkel.svg">
  <img alt="Agent Light · Digital Engineering · DEB" src="docs/brand/logo/logo-hell.svg" width="360">
</picture>

[![CI](https://github.com/DEB-Daniel/DEB-Agent-Light/actions/workflows/ci.yml/badge.svg)](https://github.com/DEB-Daniel/DEB-Agent-Light/actions/workflows/ci.yml)

**Bau dir das Licht, das dir sagt, wann dein KI-Agent dich braucht. Und lern dabei, wie es funktioniert.**

Lila atmen heißt „Claude wartet auf dich“, Rot blitzen heißt „Build kaputt“. Dieses Repo ist die **Lernfassung** von Agent Light: halb fertig, mit Lücken zum Selbstfüllen. Du forkst es, arbeitest dich durch neun Notebooks und hast am Ende ein Gerät auf dem Tisch, dessen wichtigste Teile du selbst gebaut hast, von der Physik der LED bis zur KI.

Gemacht von Studierenden des Studiengangs **[Digital Engineering (DEB)](https://www.hs-esslingen.de/wirtschaft-und-technik/studienangebot/bachelorstudiengaenge/digital-engineering-b-eng)** an der Hochschule Esslingen, Campus Göppingen. Die Aufgaben sind so aufgebaut wie bei uns im Studium: Theorie kurz erklärt, dann selbst rechnen und programmieren, am Ende ein offenes Projekt.

**[Simulator im Browser](https://deb-daniel.github.io/agent-tower/simulator/)** · **[Erste Schritte](docs/01_ERSTE_SCHRITTE.md)** · **[Notebooks](notebooks/)** · **[Hardware](docs/02_HARDWARE.md)** · **[Fertige Lösung](https://github.com/DEB-Daniel/agent-tower)**

## In 5 Minuten starten

1. Oben rechts auf **Fork** klicken. Jetzt hast du deine eigene Kopie.
2. [uv installieren](docs/01_ERSTE_SCHRITTE.md#1-uv-installieren) (ein Befehl, holt sich Python selbst).
3. Deinen Fork klonen und starten:

```bash
git clone https://github.com/DEIN-NAME/DEB-Agent-Light
cd DEB-Agent-Light
uv sync                  # richtet alles ein, 1 bis 2 Minuten
uv run jupyter lab       # öffnet die Notebooks im Browser
```

Kein Git? Dann **Code → Download ZIP**. Mehr Hilfe, auch für VS Code und Windows: [Erste Schritte](docs/01_ERSTE_SCHRITTE.md).

## Der Lernpfad

| | Notebook | Darum geht es | Im Studium (DEB) |
|---|---|---|---|
| 0 | [Start: Dein Bausatz](notebooks/2-normal/00_start.ipynb) | Wie die Notebooks funktionieren, Teile auswählen | |
| 1 | [Die Lichtsprache](notebooks/2-normal/01_lichtsprache.ipynb) | Welcher Zustand gewinnt? Farben als Zahlen, eigener Zustand | Informatik 1 · NutzerInnenverhalten |
| 2 | [Strom und LED](notebooks/2-normal/02_strom_und_led.ipynb) | Photonen, Vorwiderstand, reicht USB für 20 LEDs? | Elektrotechnik 1 · Elektronik |
| 3 | [Die Datenleitung](notebooks/2-normal/03_datenleitung.ipynb) | 24 Bit pro LED, Impulse in Mikrosekunden | Elektronik · Technische Informatik |
| 4 | [PWM und das Auge](notebooks/2-normal/04_pwm_und_auge.ipynb) | Dimmen durch schnelles Schalten, warum halb nicht halb hell ist | Elektronik · NutzerInnenverhalten |
| 5 | [Licht in Bewegung](notebooks/2-normal/05_animation.ipynb) | Atmen als Schwingung, eigener Herzschlag | Physik |
| 6 | [Woher weiß das Licht, was Claude tut?](notebooks/2-normal/06_hooks.ipynb) | Hooks, JSON, HTTP, Zustandsautomat | Technische Informatik |
| 7 | [Eine KI, die Fehler erklärt](notebooks/2-normal/07_ki_analyse.ipynb) | Logs filtern, Regeln, JSON-Schema, KI messen | KI & Data Analytics · KI-Systeme |
| 8 | [Dein Projekt](notebooks/2-normal/08_dein_projekt.ipynb) | Offene Aufgabe: Bau es in deine Richtung weiter | Digitales Projekt A/B |

Zusammen etwa 4 Stunden. Jedes Notebook steht für sich, du kannst also springen.

### Drei Stufen, du wählst

| Ordner | Für wen |
|---|---|
| [`notebooks/1-einfach/`](notebooks/1-einfach/) | Du hast noch nie programmiert. Das Gerüst steht, du füllst Lücken, Tipps stehen offen da. Notebook 0 bringt dir das nötige Python in 5 Minuten bei. |
| [`notebooks/2-normal/`](notebooks/2-normal/) | Du hast schon ein paar kleine Projekte gemacht. Gleiches Gerüst, Tipps sind eingeklappt. |
| [`notebooks/3-schwer/`](notebooks/3-schwer/) | Du programmierst gern. Nur Funktionskopf und Aufgabe, den Rest schreibst du selbst. |

Die Prüfzellen sind in allen Stufen gleich. Wechseln geht jederzeit. Die Musterlösungen liegen im Branch [`loesungen`](https://github.com/DEB-Daniel/DEB-Agent-Light/tree/loesungen/loesungen), erst selbst probieren.

**Fortschritt:** Jedes Mal, wenn du in deinen Fork pushst, rechnet GitHub aus, wie viele Prüfungen schon grün sind (Tab **Actions → Fortschritt**). Lokal geht das mit `uv run python werkzeug/fortschritt.py notebooks/2-normal`.

## Was du brauchst

| Ziel | Hardware | Kosten |
|---|---|---|
| Notebooks und Simulator | nur deinen PC | 0 € |
| Echtes Licht | ESP32-Board, LED-Ring, USB-Kabel | ca. 20 bis 30 € |
| Mit Gehäuse | Zugang zu einem 3D-Drucker | ca. 2 € Filament |
| Agent wartet auf dich | [Claude Code](https://claude.com/claude-code) (Abo) oder [Gemini CLI](https://github.com/google-gemini/gemini-cli) (kostenlos) | optional |

Genaue Liste mit Links: [Voraussetzungen](docs/00_VORAUSSETZUNGEN.md). Der Bausatz ist modular: drei Boards, Ring oder einzelne RGB-LED, mit oder ohne Gehäuse.

## Lichtsprache

| Licht | Muster | Bedeutung |
|---|---|---|
| Lila | atmet | Agent wartet auf dich (Frage oder Freigabe) |
| Rot | blitzt doppelt | Build fehlgeschlagen |
| Gelb | Lauflicht | Build läuft |
| Lila | Lauflicht, gedimmt | Agent arbeitet |
| Grün | blitzt einmal, dann ruhig | Agent fertig bzw. Tests bestanden |
| Blau | ganz schwach | nichts los |
| Weiß | blinkt | keine Verbindung |

Leuchten mehrere Dinge gleichzeitig, gewinnt das oberste. Warum es genau diese Farben sind, steht in [Farben und Schrift](docs/brand/BRAND.md). Halt dein Handy an die Seite der Lampe, dann zeigt dir der NFC-Tag dieselbe Tabelle.

## So arbeiten wir

Das Repo ist aufgebaut wie unsere Projekte im Studium: **uv** für Python, **Tests** mit pytest, **CI** auf GitHub, jede Änderung über **Issue → Branch → Pull Request**. Was das ist und warum man das so macht: [So arbeiten wir](docs/03_SO_ARBEITEN_WIR.md).

| Ordner | Inhalt |
|---|---|
| [`notebooks/`](notebooks/) | Der Lernpfad in drei Stufen |
| [`bridge/`](bridge/) | Python-Programm auf deinem PC: Hooks, Zustände, Simulator-Server, Tests |
| [`firmware/`](firmware/) | Code für den ESP (PlatformIO) |
| [`simulator/`](simulator/index.html) | Das Licht im Browser, ersetzt die Hardware |
| [`docs/`](docs/) | Anleitungen |
| [`werkzeug/`](werkzeug/) | Fortschritt prüfen |
| [`PROJEKT.md`](PROJEKT.md) | Deine offene Aufgabe, von dir ausgefüllt |

## Und dann?

Dein Fork zeigt, was du gebaut hast. Du kannst ihn in einer Bewerbung verlinken (ob und wie das zählt, entscheidet die Hochschule, versprechen können wir nichts) oder einfach zum [Studieninfotag](https://www.hs-esslingen.de/studium/studienorientierung/studieninfotag) in Göppingen mitbringen und uns fragen, wie es im Studium weitergeht. Alles zum Studiengang: [Digital Engineering (B.Eng.)](https://www.hs-esslingen.de/wirtschaft-und-technik/studienangebot/bachelorstudiengaenge/digital-engineering-b-eng).

Fragen oder einen Fehler gefunden? [Issue aufmachen](https://github.com/DEB-Daniel/DEB-Agent-Light/issues), wir antworten.

Lizenz: [MIT](LICENSE). Die Modulnamen stammen aus der [Studien- und Prüfungsordnung DEB 2.0](https://www2.hs-esslingen.de/public/Bekanntmachungen/_public/Studierende/SPO/Studiengaenge/Digital%20Engineering%20DEB%20(B.Eng.)/2.0_DEB_Stand_2026-02-03_ab_SoSe2026.pdf), die Inhalte aus dem [Modulhandbuch DEB](https://www.hs-esslingen.de/fileadmin/media/Fakultaeten/wt/Studienangebot/Bachelorstudiengaenge/DEB/Modulhandbuch_DEB-V1.2.pdf).
