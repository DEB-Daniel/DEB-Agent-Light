# Probleme und Lösungen

| Problem | Lösung |
|---|---|
| `uv` wird nicht gefunden | Nach der Installation ein **neues** Terminal öffnen. Windows: notfalls PC neu starten. |
| `uv sync` bricht ab | Internetverbindung prüfen. Hinter einem Schul- oder Firmen-Proxy klappt es oft nicht, dann zu Hause probieren. |
| Jupyter findet `helfer` nicht | Notebook aus dem Ordner seiner Stufe öffnen (z. B. `notebooks/1-einfach/`), nicht einzeln herunterladen. |
| VS Code: kein Kernel | Oben rechts „Select Kernel“ → Python Environments → `.venv` (im Projektordner). |
| `✗ Hier ist noch ein TODO offen` | Eine Funktion gibt noch `...` oder nichts zurück. Such in der Zelle darüber nach `TODO`. |
| Prüfzelle bleibt rot, obwohl alles stimmt | Erst die Zelle mit deinem Code nochmal ausführen, dann die Prüfzelle. Notfalls **Kernel → Restart** und alle Zellen von oben. |
| Simulator: „Browser-Modus“ statt „mit Bridge verbunden“ | Bridge läuft nicht. `start.bat` bzw. `sh start.sh` starten und offen lassen. |
| Windows fragt nach der Firewall | „Private Netzwerke“ erlauben. Sonst findet die Lampe die Bridge im WLAN nicht. |
| Board wird beim Flashen nicht gefunden | Anderes USB-Kabel (viele laden nur). Windows: CH340-Treiber für ESP32 30-Pin und D1 mini installieren. Linux: `sudo usermod -aG dialout $USER`, neu anmelden. |
| Board startet neu, wenn es hell wird | USB liefert zu wenig Strom. In `firmware/lampe.ini` `strom_ma = 350` eintragen und neu aufspielen. |
| Build: Pin passt nicht zum Board | Die Meldung sagt, welcher Pin. In `firmware/lampe.ini` ändern oder `auto` eintragen. |
| `Agent Light läuft schon` | Die Bridge läuft schon in einem anderen Fenster. Das nutzen oder dort mit `Strg` + `C` beenden. |
| `address already in use` | Ein anderes Programm nutzt Port 8787. Beende es und starte Agent Light neu. |
| Im Fork gibt es keinen Tab **Issues** | Ist bei Forks aus. **Settings → General → Features → Issues** anhaken. |
| Mein Pull Request ging ans Original-Repo | Schließen und neu öffnen, dabei oben bei **base repository** deinen eigenen Fork wählen. |
| Upload hängt | BOOT-Taste halten, kurz RESET drücken, BOOT loslassen, nochmal. |
| Licht blinkt weiß | Kein WLAN. Name und Passwort auf der Flash-Seite neu eingeben, nur 2,4 GHz geht. Oder per USB-Kabel betreiben. |
| Licht atmet weiß | WLAN ok, aber keine Bridge. Läuft sie? Gleiches WLAN? Im Simulator auf „Erlauben“ geklickt? |
| Farben vertauscht | Ring oder Band: in `firmware/lampe.ini` `farbfolge = RGB` statt `GRB` (Notebook 3 erklärt, warum). RGB-LED: `pin_rot`, `pin_gruen`, `pin_blau` tauschen. Alles verkehrt herum hell? `langes_bein = plus`. |
| Dein KI-Tool ändert das Licht nicht | Nach `verbinden.bat` das KI-Tool neu starten, bei Codex die Hooks mit `/hooks` freigeben. Bridge muss laufen. |
| Ollama: „läuft nicht“ | Ollama-App starten, dann `ollama pull qwen2.5:3b`. Notebook 7 klappt auch ohne. |

Nicht dabei? [Issue aufmachen](https://github.com/DEB-Daniel/DEB-Agent-Light/issues) mit Fehlermeldung (kopiert, kein Foto) und Betriebssystem.
