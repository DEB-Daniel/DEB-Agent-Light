"""Bridge bei der Windows-Anmeldung von selbst starten (ohne Fenster).

    python -m agent_light.autostart            # einschalten
    python -m agent_light.autostart --remove   # wieder ausschalten

Legt eine geplante Aufgabe „Agent Light“ für das eigene Konto an, ohne Adminrechte. Sie startet
direkt bei der Anmeldung. Der Autostart-Ordner kommt dagegen erst nach allen anderen
Startprogrammen dran, das hat auf einem vollen PC über zwei Minuten gedauert.
Erlaubt Windows die Aufgabe nicht, bleibt die Verknüpfung im Autostart-Ordner als Ersatz.
Beenden kann man die unsichtbare Bridge mit stop.bat, ihre Meldungen stehen in bridge/agent_light.log.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

BRIDGE = Path(__file__).resolve().parents[1]
WINDOWS = os.name == "nt"
NAME = "Agent Light.lnk"
# Die Pfade kommen über Umgebungsvariablen, damit Leer- und Sonderzeichen keine Rolle spielen
# Ohne Zeitlimit und auch im Akkubetrieb, sonst beendet Windows die Bridge irgendwann
TASK = ("$ErrorActionPreference = 'Stop'; $u = [Security.Principal.WindowsIdentity]::GetCurrent().Name; "
        "$a = New-ScheduledTaskAction -Execute $env:AL_EXE -Argument '-m agent_light' -WorkingDirectory $env:AL_DIR; "
        "$t = New-ScheduledTaskTrigger -AtLogOn -User $u; "
        "$s = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries "
        "-ExecutionTimeLimit ([TimeSpan]::Zero) -Priority 5; "
        "$p = New-ScheduledTaskPrincipal -UserId $u -LogonType Interactive -RunLevel Limited; "
        "Register-ScheduledTask -TaskName 'Agent Light' -Description 'Agent Light Bridge' "
        "-Action $a -Trigger $t -Settings $s -Principal $p -Force | Out-Null")
UNTASK = ("$t = Get-ScheduledTask -TaskName 'Agent Light' -ErrorAction SilentlyContinue; "
          "if ($t) { $t | Unregister-ScheduledTask -Confirm:$false -ErrorAction Stop }")
SCRIPT = ("$s = (New-Object -ComObject WScript.Shell).CreateShortcut($env:AL_LINK); "
          "$s.TargetPath = $env:AL_EXE; $s.Arguments = '-m agent_light'; "
          "$s.WorkingDirectory = $env:AL_DIR; $s.Description = 'Agent Light Bridge'; $s.Save()")


def link_path(appdata: str) -> Path:
    return Path(appdata) / "Microsoft/Windows/Start Menu/Programs/Startup" / NAME


def pythonw(exe: str) -> Path:
    """Python ohne Konsolenfenster, liegt neben dem normalen."""
    return Path(exe).with_name("pythonw.exe")


def powershell(script: str, env: dict[str, str] | None = None) -> bool:
    return subprocess.run(["powershell", "-NoProfile", "-Command", script], env=env).returncode == 0


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description="Bridge bei der Windows-Anmeldung starten")
    ap.add_argument("--remove", action="store_true", help="Autostart wieder ausschalten")
    a = ap.parse_args(argv)
    if not WINDOWS:
        sys.exit("Das geht nur unter Windows. Unter Linux/macOS start.sh bei den Startprogrammen eintragen.")

    link = link_path(os.environ["APPDATA"])
    if a.remove:
        link.unlink(missing_ok=True)
        if not powershell(UNTASK):
            sys.exit("Die Aufgabe „Agent Light“ ließ sich nicht löschen, bitte in der Aufgabenplanung entfernen.")
        print("Autostart ist aus. Eine laufende Bridge beendest du mit stop.bat.")
        return
    exe = pythonw(sys.executable)
    if not exe.exists():
        sys.exit(f"{exe} fehlt, der Autostart wurde nicht eingerichtet.")
    env = {**os.environ, "AL_LINK": str(link), "AL_EXE": str(exe), "AL_DIR": str(BRIDGE)}
    if powershell(TASK, env):
        link.unlink(missing_ok=True)   # sonst würde die Bridge zweimal gestartet
        print("Autostart ist an: Aufgabe „Agent Light“, startet direkt bei der Anmeldung.")
    elif powershell(SCRIPT, env):
        print(f"Autostart ist an: {link} (die schnellere Aufgabe hat Windows nicht erlaubt)")
    else:
        sys.exit("Der Autostart ließ sich nicht einrichten.")
    print("Ab der nächsten Anmeldung läuft die Bridge von selbst.")


if __name__ == "__main__":
    main()
