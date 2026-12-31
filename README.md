<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/brand/logo/logo-dunkel.svg">
  <img alt="Agent Light · Digital Engineering · DEB" src="docs/brand/logo/logo-hell.svg" width="360">
</picture>

[![CI](https://github.com/DEB-Daniel/DEB-Agent-Light/actions/workflows/ci.yml/badge.svg)](https://github.com/DEB-Daniel/DEB-Agent-Light/actions/workflows/ci.yml)

**Bau dir das Licht, das dir sagt, wann dein KI-Agent dich braucht. Und lern dabei, wie es funktioniert.**

<a href="https://deb-daniel.github.io/DEB-Agent-Light/"><img src="docs/img/lampe.webp" width="720" alt="Die Lampe leuchtet lila, solange der Agent arbeitet, und wird grün, wenn er fertig ist."></a>

Lila blitzen heißt „Claude wartet auf dich“, Rot blinken heißt „Build kaputt“. Dieses Repo ist die **Lernfassung** von Agent Light: halb fertig, mit Lücken zum Selbstfüllen. Du forkst es, arbeitest dich durch neun Notebooks und hast am Ende eine Lampe auf dem Tisch, deren wichtigste Teile du selbst verstanden und gebaut hast.

Gemacht von Studierenden des Studiengangs **[Digital Engineering (DEB)](https://www.hs-esslingen.de/wirtschaft-und-technik/studienangebot/bachelorstudiengaenge/digital-engineering-b-eng)** an der Hochschule Esslingen, Campus Göppingen.

**[Simulator im Browser](https://deb-daniel.github.io/DEB-Agent-Light/simulator/)** · **[Erste Schritte](docs/01_ERSTE_SCHRITTE.md)** · **[Notebooks](notebooks/)** · **[Hardware](docs/02_HARDWARE.md)** · **[Alle Anleitungen](docs/README.md)** · **[Musterlösungen](https://github.com/DEB-Daniel/DEB-Agent-Light/tree/loesungen/loesungen)**

## Loslegen

Zum Anfangen reicht dein PC, ganz ohne Hardware. Dein Betriebssystem ist egal: Alles läuft auf Windows, macOS und Linux.

1. Oben rechts auf **Fork** klicken. Jetzt hast du deine eigene Kopie.
2. [uv installieren](docs/01_ERSTE_SCHRITTE.md#1-uv-installieren) (ein Befehl, holt sich Python selbst).
3. Deinen Fork klonen und starten:

```bash
git clone https://github.com/DEIN-NAME/DEB-Agent-Light
cd DEB-Agent-Light
uv sync                  # richtet alles ein, 1 bis 2 Minuten
uv run jupyter lab       # öffnet die Notebooks im Browser
```

Kein Git? Dann **Code → Download ZIP**. Jeder Schritt genau erklärt: [Erste Schritte](docs/01_ERSTE_SCHRITTE.md).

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

Die Notebooks 0 bis 7 dauern zusammen etwa 4 Stunden, jedes steht für sich, du kannst also springen. Die Zeiten sind geschätzt.

### Drei Stufen, du wählst

| Ordner | Für wen |
|---|---|
| [`1-einfach`](notebooks/1-einfach/) | Du hast noch nie programmiert. Du füllst Lücken, die Tipps stehen offen da. |
| [`2-normal`](notebooks/2-normal/) | Du hast schon ein paar kleine Projekte gemacht. Die Tipps sind eingeklappt. |
| [`3-schwer`](notebooks/3-schwer/) | Du programmierst gern. Nur Funktionskopf und Aufgabe, den Rest schreibst du selbst. |

Prüfzellen sagen dir sofort, ob es passt. Wie viele schon grün sind, zählt GitHub bei jedem Push mit (Tab **Actions → Fortschritt**).

## Die Lampe bauen

<img src="docs/img/lampe_foto.webp" width="300" align="right" alt="Foto der fertigen Lampe auf einem Holztisch. Sie leuchtet lila, oben steht DEB, vorne AGENT LIGHT.">

Das Foto zeigt unsere fertige Lampe. Der Bausatz ist komplett modular, du suchst dir aus:

- **ein Board**, am besten einen ESP32 mit 30 Pins (ESP32-C3 und ESP8266 gehen auch)
- **ein Licht**, am besten den Grove-Ring mit 20 LEDs (oder ein LED-Band oder eine einzelne RGB-LED)
- **ein USB-C-Kabel**, das Daten überträgt
- wenn du magst, ein **Gehäuse** aus dem [3D-Drucker](gehaeuse/), ganz ohne Schrauben

Das kostet etwa 15 bis 30 € und dauert einen Abend. ESP32 mit Grove-Ring geht ohne Löten. Was du gebaut hast, stellst du in einer einzigen Datei ein: [`firmware/lampe.ini`](firmware/lampe.ini).

**[Einkaufsliste](docs/00_VORAUSSETZUNGEN.md)** · **[Bauanleitung](docs/02_HARDWARE.md)** · **[KI-Tool verbinden](docs/05_KI_VERBINDEN.md)** (Claude Code, Codex oder Antigravity)

<br clear="right">

<img src="docs/img/explosion.webp" width="720" alt="Die Lampe in Einzelteilen: Diffusor, LED-Ring, Sockel, Kassette mit dem Mikrocontroller, Boden.">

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

Leuchten mehrere Dinge gleichzeitig, gewinnt das oberste. Warum es genau diese Farben sind, steht im [Farbplan](docs/FARBPLAN.md).

## Und dann?

<a href="https://www.hs-esslingen.de/"><img src="docs/brand/logo/hs-esslingen.svg" width="168" alt="Hochschule Esslingen"></a>

Dein Fork zeigt, was du gebaut hast. Bring deine Lampe zum [Studieninfotag](https://www.hs-esslingen.de/studium/studienorientierung/studieninfotag) mit oder schick uns den Link als [Issue](https://github.com/DEB-Daniel/DEB-Agent-Light/issues), und frag uns, wie es im Studium weitergeht. Du willst dein Hobby zum Beruf machen? DEB ist zulassungsfrei, du [schreibst dich direkt ein](https://www.hs-esslingen.de/studium/bewerbung-und-studienbeginn/online-bewerben), ohne NC und ohne Auswahlverfahren. Alles zum Studiengang: [Digital Engineering (B.Eng.)](https://www.hs-esslingen.de/wirtschaft-und-technik/studienangebot/bachelorstudiengaenge/digital-engineering-b-eng).

Fragen oder einen Fehler gefunden? [Issue aufmachen](https://github.com/DEB-Daniel/DEB-Agent-Light/issues), wir antworten.

Lizenz: [MIT](LICENSE). Das Logo der Hochschule Esslingen gehört der Hochschule und fällt nicht unter diese Lizenz. Agent Light ist ein Projekt von Studierenden, nicht der Hochschule selbst. Die Modulnamen stammen aus der [Studien- und Prüfungsordnung DEB 2.0](https://www2.hs-esslingen.de/public/Bekanntmachungen/_public/Studierende/SPO/Studiengaenge/Digital%20Engineering%20DEB%20(B.Eng.)/2.0_DEB_Stand_2026-02-03_ab_SoSe2026.pdf), die Inhalte aus dem [Modulhandbuch DEB](https://www.hs-esslingen.de/fileadmin/media/Fakultaeten/wt/Studienangebot/Bachelorstudiengaenge/DEB/Modulhandbuch_DEB-V1.2.pdf).
