<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/brand/logo/logo-dunkel.svg">
  <img alt="Agent Light · Digital Engineering · DEB" src="docs/brand/logo/logo-hell.svg" width="360">
</picture>

[![CI](https://github.com/DEB-Daniel/DEB-Agent-Light/actions/workflows/ci.yml/badge.svg)](https://github.com/DEB-Daniel/DEB-Agent-Light/actions/workflows/ci.yml)

**Bau dir das Licht, das dir sagt, wann dein KI-Agent dich braucht. Und lern dabei, wie es funktioniert.**

<a href="https://deb-daniel.github.io/DEB-Agent-Light/"><img src="docs/img/lampe.webp" width="720" alt="Die Lampe leuchtet lila, solange der Agent arbeitet, und wird grün, wenn er fertig ist."></a>

Lila blitzen heißt „Claude wartet auf dich“, Rot blinken heißt „Build kaputt“. Dieses Repo ist die **Lernfassung** von Agent Light: halb fertig, mit Lücken zum Selbstfüllen. Du forkst es, arbeitest dich durch neun Notebooks und hast am Ende eine Lampe auf dem Tisch, deren wichtigste Teile du selbst verstanden und gebaut hast.

Gemacht von Studierenden des Studiengangs **[Digital Engineering (DEB)](https://www.hs-esslingen.de/wirtschaft-und-technik/studienangebot/bachelorstudiengaenge/digital-engineering-b-eng)** an der Hochschule Esslingen, Campus Göppingen. Die Aufgaben sind so aufgebaut wie bei uns im Studium: Theorie kurz erklärt, dann selbst rechnen und programmieren, am Ende ein offenes Projekt.

**[Simulator im Browser](https://deb-daniel.github.io/DEB-Agent-Light/simulator/)** · **[Erste Schritte](docs/01_ERSTE_SCHRITTE.md)** · **[Notebooks](notebooks/)** · **[Hardware](docs/02_HARDWARE.md)** · **[Alle Anleitungen](docs/README.md)** · **[Musterlösungen](https://github.com/DEB-Daniel/DEB-Agent-Light/tree/loesungen/loesungen)**

## Das brauchst du

Zum Anfangen reicht dein PC: Notebooks und Simulator laufen ohne Hardware. Für die echte Lampe kommt Folgendes dazu. Die vollständige Liste mit Kauflinks steht in [Voraussetzungen](docs/00_VORAUSSETZUNGEN.md).

| | Was | Gut zu wissen |
|---|---|---|
| **Hardware** | Ein Board (ESP32 30-Pin empfohlen, ESP32-C3 oder ESP8266 gehen auch), ein Licht (Grove-LED-Ring mit 20 LEDs, LED-Band oder eine einzelne RGB-LED), USB-C-Kabel, das Daten überträgt | ca. 15 bis 30 €. Ohne Löten: ESP32 mit Grove-Ring. Löten musst du beim ESP8266 und meist beim LED-Band |
| **Software** | PC mit Windows, Linux oder macOS, [uv](https://docs.astral.sh/uv/getting-started/installation/), Chrome oder Edge zum Flashen im Browser | Optional: ein KI-Agent wie [Claude Code](https://claude.com/claude-code), [Codex](https://developers.openai.com/codex/cli) oder [Antigravity](https://antigravity.google) ([so verbindest du ihn](docs/05_KI_VERBINDEN.md)) und [Ollama](https://ollama.com) für die lokale KI |
| **3D-Drucker** | Für das Gehäuse aus Sockel, Boden, Kassette und Diffusor, Druckdateien (3MF) und CAD (STEP) im Ordner [`gehaeuse/`](gehaeuse/) | Optional, ca. 2 € Filament. Ohne Gehäuse leuchtet der Ring genauso |

<img src="docs/img/explosion.webp" width="720" alt="Die Lampe in Einzelteilen: Diffusor, LED-Ring, Sockel, Kassette mit dem Mikrocontroller, Boden.">

Der Bausatz ist modular: drei Boards, Ring, LED-Band oder einzelne RGB-LED, mit oder ohne Gehäuse, und drei KI-Tools zur Auswahl. Was du gebaut hast, stellst du in einer einzigen Datei ein, [`firmware/lampe.ini`](firmware/lampe.ini).

**Und dein Betriebssystem ist egal:** Alles läuft auf Windows, macOS und Linux. Start, KI-Tools, Notebooks und Firmware-Build prüft GitHub automatisch auf allen drei Systemen. Mit echter Lampe am USB-Kabel haben wir es bisher unter Windows ausprobiert, auf dem Mac noch nicht.

## Loslegen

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

| | Notebook | Darum geht es | Im Studium (DEB) | ca. Zeit |
|---|---|---|---|---|
| 0 | [Start: Dein Bausatz](notebooks/1-einfach/00_start.ipynb) | Wie die Notebooks funktionieren, Python-Crashkurs, Teile auswählen | NutzerInnenverhalten | 25 min |
| 1 | [Die Lichtsprache](notebooks/1-einfach/01_lichtsprache.ipynb) | Welcher Zustand gewinnt? Farben als Zahlen, eigener Zustand | Informatik 1 · NutzerInnenverhalten | 25 min |
| 2 | [Strom und LED](notebooks/1-einfach/02_strom_und_led.ipynb) | Photonen, Vorwiderstand, reicht USB für 20 LEDs? | Elektrotechnik 1 · Elektronik | 30 min |
| 3 | [Die Datenleitung](notebooks/1-einfach/03_datenleitung.ipynb) | 24 Bit pro LED, Impulse in Mikrosekunden | Elektronik · Technische Informatik | 30 min |
| 4 | [PWM und das Auge](notebooks/1-einfach/04_pwm_und_auge.ipynb) | Dimmen durch schnelles Schalten, warum halb nicht halb hell ist | Elektronik | 30 min |
| 5 | [Licht in Bewegung](notebooks/1-einfach/05_animation.ipynb) | Atmen als Schwingung, eigener Herzschlag | Physik | 25 min |
| 6 | [Woher weiß das Licht, was Claude tut?](notebooks/1-einfach/06_hooks.ipynb) | Hooks, JSON, HTTP, Zustandsautomat | Technische Informatik | 30 min |
| 7 | [Eine KI, die Fehler erklärt](notebooks/1-einfach/07_ki_analyse.ipynb) | Logs filtern, Regeln, JSON-Schema, KI messen | KI & Data Analytics 1 · KI-Systeme | 45 min |
| 8 | [Dein Projekt](notebooks/1-einfach/08_dein_projekt.ipynb) | Die Abschlussaufgabe: mehrere Agenten, ein Licht. Der letzte Teil ist offen. | Produktentwicklung 1 · Digitales Projekt A/B | 1 bis 2 Nachmittage |

Notebooks 0 bis 7 dauern zusammen etwa 4 Stunden, jedes steht für sich, du kannst also springen. Die Zeiten pro Notebook sind grob geschätzt, in Stufe 1 brauchst du eher länger. Für Notebook 8 rechne mit ein bis zwei Nachmittagen: erst der feste Teil (ca. 2 bis 3 Stunden), dann dein eigener, offener Teil. Dazu kommen einmal ca. 15 Minuten zum Einrichten und, wenn du die echte Lampe baust, ein Abend für Verkabeln und Flashen.

### Drei Stufen, du wählst

| Ordner | Für wen |
|---|---|
| [`notebooks/1-einfach/`](notebooks/1-einfach/) | Du hast noch nie programmiert. Das Gerüst steht, du füllst Lücken, Tipps stehen offen da. Notebook 0 bringt dir das nötige Python in 5 Minuten bei. |
| [`notebooks/2-normal/`](notebooks/2-normal/) | Du hast schon ein paar kleine Projekte gemacht. Gleiches Gerüst, Tipps sind eingeklappt. |
| [`notebooks/3-schwer/`](notebooks/3-schwer/) | Du programmierst gern. Nur Funktionskopf und Aufgabe, den Rest schreibst du selbst. |

Die Prüfzellen sind in allen Stufen gleich. Wechseln geht jederzeit. Die Musterlösungen liegen im Branch [`loesungen`](https://github.com/DEB-Daniel/DEB-Agent-Light/tree/loesungen/loesungen), erst selbst probieren.

**Fortschritt:** Jedes Mal, wenn du geänderte Notebooks in deinen Fork pushst, rechnet GitHub aus, wie viele Prüfungen schon grün sind (Tab **Actions → Fortschritt**). Lokal geht das mit `uv run python werkzeug/fortschritt.py notebooks/1-einfach` (oder deine Stufe).

## Lichtsprache

**Je heller, desto wichtiger.** Rot, Gelb und Grün kennst du von der Ampel, Lila gehört dem Agenten.

| Licht | Bedeutung | Muster |
| :-: | --- | --- |
| <img src="docs/farbplan/agent_waiting.svg" width="56" alt="Lila, blitzt zweimal"> | **Agent wartet auf dich** | Lila, blitzt zweimal, dann Pause |
| <img src="docs/farbplan/ci_failed.svg" width="56" alt="Rot, blinkt"> | **Build kaputt** | Rot, blinkt gleichmäßig |
| <img src="docs/farbplan/agent_done.svg" width="56" alt="Grün, blitzt einmal"> | **Fertig** (Agent fertig oder Build grün) | Grün, blitzt einmal, dann ruhig |
| <img src="docs/farbplan/ci_running.svg" width="56" alt="Gelb, Lauflicht"> | **Build läuft** | Gelb, Lauflicht |
| <img src="docs/farbplan/agent_working.svg" width="56" alt="Lila, Lauflicht"> | **Agent arbeitet** | Lila, Lauflicht, gedimmt |
| <img src="docs/farbplan/idle.svg" width="56" alt="Blau, steht still"> | **Ruhe** | Blau, ganz schwach |
| <img src="docs/farbplan/offline.svg" width="56" alt="Weiß, blinkt"> | **Keine Verbindung** | Weiß, blinkt langsam (kein WLAN) oder atmet (WLAN ok, keine Bridge) |

Leuchten mehrere Dinge gleichzeitig, gewinnt das oberste. Warum es genau diese Farben sind, steht im [Farbplan](docs/FARBPLAN.md). Klebst du einen NFC-Sticker in die Lampe ([Hardware](docs/02_HARDWARE.md#extra-lichtsprache-am-handy)), zeigt dein Handy beim Dranhalten dieselbe Tabelle.

## So arbeiten wir

Das Repo ist aufgebaut wie unsere Projekte im Studium: **uv** für Python, **Tests** mit pytest, **CI** auf GitHub, jede Änderung über **Issue → Branch → Pull Request**. Was das ist und warum man das so macht: [So arbeiten wir](docs/03_SO_ARBEITEN_WIR.md).

| Ordner | Inhalt |
|---|---|
| [`notebooks/`](notebooks/) | Der Lernpfad in drei Stufen |
| [`bridge/`](bridge/) | Python-Programm auf deinem PC: Hooks, Zustände, Simulator-Server, Tests |
| [`firmware/`](firmware/) | Code für den ESP (PlatformIO) |
| [`gehaeuse/`](gehaeuse/) | Gehäuse zum Drucken (3MF) und Weiterbauen (STEP) |
| [`simulator/`](simulator/index.html) | Das Licht im Browser, ersetzt die Hardware |
| [`examples/`](examples/) | Beispiel für die Hook-Einstellungen von Claude Code |
| [`protocol/`](protocol/) | Welche Nachrichten Bridge und Lampe austauschen (JSON-Schema) |
| [`docs/`](docs/README.md) | Alle Anleitungen, mit Übersicht |
| [`werkzeug/`](werkzeug/) | Fortschritt prüfen |
| [`PROJEKT.md`](PROJEKT.md) | Deine offene Aufgabe, von dir ausgefüllt |
| `start`, `stop`, `verbinden` | Bridge und Simulator starten oder beenden, KI-Tool verbinden. Windows: `.bat` doppelklicken, macOS und Linux: `sh start.sh`, `sh verbinden.sh`, beenden mit `Strg` + `C` |

## Und dann?

<a href="https://www.hs-esslingen.de/"><img src="docs/brand/logo/hs-esslingen.svg" width="168" alt="Hochschule Esslingen"></a>

Dein Fork zeigt, was du gebaut hast. Bring deine Lampe zum [Studieninfotag](https://www.hs-esslingen.de/studium/studienorientierung/studieninfotag) mit oder schick uns den Link als [Issue](https://github.com/DEB-Daniel/DEB-Agent-Light/issues), und frag uns, wie es im Studium weitergeht. Du willst dein Hobby zum Beruf machen? DEB ist zulassungsfrei, du [schreibst dich direkt ein](https://www.hs-esslingen.de/studium/bewerbung-und-studienbeginn/online-bewerben), ohne NC und ohne Auswahlverfahren. Alles zum Studiengang: [Digital Engineering (B.Eng.)](https://www.hs-esslingen.de/wirtschaft-und-technik/studienangebot/bachelorstudiengaenge/digital-engineering-b-eng).

Fragen oder einen Fehler gefunden? [Issue aufmachen](https://github.com/DEB-Daniel/DEB-Agent-Light/issues), wir antworten.

Lizenz: [MIT](LICENSE). Das Logo der Hochschule Esslingen gehört der Hochschule und fällt nicht unter diese Lizenz. Agent Light ist ein Projekt von Studierenden, nicht der Hochschule selbst. Die Modulnamen stammen aus der [Studien- und Prüfungsordnung DEB 2.0](https://www2.hs-esslingen.de/public/Bekanntmachungen/_public/Studierende/SPO/Studiengaenge/Digital%20Engineering%20DEB%20(B.Eng.)/2.0_DEB_Stand_2026-02-03_ab_SoSe2026.pdf), die Inhalte aus dem [Modulhandbuch DEB](https://www.hs-esslingen.de/fileadmin/media/Fakultaeten/wt/Studienangebot/Bachelorstudiengaenge/DEB/Modulhandbuch_DEB-V1.2.pdf).
