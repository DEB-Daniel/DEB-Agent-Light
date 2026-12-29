"""Start: python -m agent_light [--open]  (Umgebungsvariablen: AGENT_LIGHT_HOST, AGENT_LIGHT_PORT, AGENT_LIGHT_TOKEN)

--open öffnet den Simulator im Browser, sobald die Bridge läuft (nutzen start.bat / start.sh).
Ohne Konsole (pythonw, Autostart) gehen alle Meldungen nach bridge/agent_light.log.
"""
import os
import secrets
import sys
import threading
import webbrowser
from pathlib import Path

import httpx
import uvicorn

from .discovery import local_ip
from .server import create_app


def load_env(path: str = ".env") -> None:
    """Minimaler .env-Leser (KEY=wert, # Kommentare), überschreibt nichts Gesetztes."""
    if not os.path.exists(path):
        return
    for line in open(path, encoding="utf-8"):
        line = line.split(" #")[0].strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def ensure_token(path: str = ".env") -> str:
    """Ohne Token erzeugt die Bridge selbst eins und merkt es sich in .env.

    Das Token brauchen nur Geräte im WLAN, die per config.h verbunden werden.
    Auf dem PC selbst (Hooks, Simulator, Skripte) und für gekoppelte Geräte nicht.
    """
    token = os.environ.get("AGENT_LIGHT_TOKEN", "")
    if token:
        return token
    token = secrets.token_hex(8)
    lines = open(path, encoding="utf-8").read().splitlines() if os.path.exists(path) else []
    lines = [ln for ln in lines if not ln.strip().startswith("AGENT_LIGHT_TOKEN=")]
    lines.append(f"AGENT_LIGHT_TOKEN={token}            # automatisch erzeugt")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    os.environ["AGENT_LIGHT_TOKEN"] = token
    print("Neues Token erzeugt und in .env gespeichert.")
    return token


def already_running(port: int) -> bool:
    """Läuft hier schon eine Bridge, z. B. aus dem Autostart?"""
    try:
        r = httpx.get(f"http://127.0.0.1:{port}/", timeout=2, trust_env=False)
        return r.status_code == 200 and "Agent Light" in r.text
    except httpx.HTTPError:
        return False


def main() -> None:
    # .env, devices.json und Verlauf liegen immer in bridge/, egal von wo aus gestartet wird
    os.chdir(Path(__file__).resolve().parents[1])
    hidden = sys.stdout is None   # pythonw hat keine Konsole, uvicorn braucht aber eine Ausgabe
    if hidden:
        sys.stdout = sys.stderr = open("agent_light.log", "w", encoding="utf-8", buffering=1)
    load_env()
    token = ensure_token()
    host = os.environ.get("AGENT_LIGHT_HOST", "0.0.0.0")
    port = int(os.environ.get("AGENT_LIGHT_PORT", "8787"))
    lan = host != "127.0.0.1"
    if already_running(port):
        print(f"Agent Light läuft schon: http://localhost:{port}"
              " (beenden: das andere Fenster schließen, unter Windows auch stop.bat)")
        if "--open" in sys.argv:
            webbrowser.open(f"http://localhost:{port}")
        return
    print(f"\nAgent Light Bridge: http://localhost:{port}")
    if lan and not hidden:   # das Token gehört nicht in eine Log-Datei
        print(f"Im WLAN unter {local_ip()}:{port}. Lampe mit config.h: BRIDGE_TOKEN \"{token}\"")
        print("Windows fragt evtl. nach der Firewall: „Private Netzwerke“ erlauben.\n")
    os.environ.setdefault("AGENT_LIGHT_DEVICES", "devices.json")
    os.environ.setdefault("AGENT_LIGHT_SETTINGS", "settings.json")
    print(f"Helligkeit und Nachtmodus: http://localhost:{port}/einstellen (dort auch der QR-Code fürs Handy)")
    if "--open" in sys.argv:
        threading.Timer(1.5, webbrowser.open, [f"http://localhost:{port}"]).start()
    app = create_app(token=token, announce_port=port if lan else None,
                     serial_port=os.environ.get("AGENT_LIGHT_SERIAL") or "auto",
                     cloud_topic=os.environ.get("AGENT_LIGHT_NTFY_TOPIC", ""))
    server = uvicorn.Server(uvicorn.Config(app, host=host, port=port, access_log=not hidden))
    app.state.stop = lambda: setattr(server, "should_exit", True)
    server.run()


if __name__ == "__main__":
    main()
