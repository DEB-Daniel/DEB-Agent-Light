"""Bridge bei der Windows-Anmeldung von selbst starten (ohne Fenster).

    python -m agent_light.autostart            # einschalten
    python -m agent_light.autostart --remove   # wieder ausschalten

Legt nur eine Verknüpfung in den Autostart-Ordner des eigenen Kontos, ohne Adminrechte.
Man sieht sie auch unter Windows-Einstellungen > Apps > Autostart und kann sie dort abschalten.
Beenden kann man die unsichtbare Bridge mit stop.bat, ihre Meldungen stehen in bridge/agent_light.log.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

BRIDGE = Path(__file__).resolve().parents[1]
NAME = "Agent Light.lnk"
# Die Pfade kommen über Umgebungsvariablen, damit Leer- und Sonderzeichen keine Rolle spielen
SCRIPT = ("$s = (New-Object -ComObject WScript.Shell).CreateShortcut($env:AL_LINK); "
          "$s.TargetPath = $env:AL_EXE; $s.Arguments = '-m agent_light'; "
          "$s.WorkingDirectory = $env:AL_DIR; $s.Description = 'Agent Light Bridge'; $s.Save()")


def link_path(appdata: str) -> Path:
    return Path(appdata) / "Microsoft/Windows/Start Menu/Programs/Startup" / NAME


def pythonw(exe: str) -> Path:
    """Python ohne Konsolenfenster, liegt neben dem normalen."""
    return Path(exe).with_name("pythonw.exe")


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description="Bridge bei der Windows-Anmeldung starten")
    ap.add_argument("--remove", action="store_true", help="Autostart wieder ausschalten")
    a = ap.parse_args(argv)
    if os.name != "nt":
        sys.exit("Das geht nur unter Windows. Unter Linux/macOS start.sh bei den Startprogrammen eintragen.")

    link = link_path(os.environ["APPDATA"])
    if a.remove:
        link.unlink(missing_ok=True)
        print("Autostart ist aus. Eine laufende Bridge beendest du mit stop.bat.")
        return
    exe = pythonw(sys.executable)
    if not exe.exists():
        sys.exit(f"{exe} fehlt, der Autostart wurde nicht eingerichtet.")
    env = {**os.environ, "AL_LINK": str(link), "AL_EXE": str(exe), "AL_DIR": str(BRIDGE)}
    subprocess.run(["powershell", "-NoProfile", "-Command", SCRIPT], env=env, check=True)
    print(f"Autostart ist an: {link}")
    print("Ab der nächsten Anmeldung läuft die Bridge von selbst.")


if __name__ == "__main__":
    main()
