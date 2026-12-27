"""MCP-Server: Der KI-Agent kann das Licht selbst steuern.

Hooks melden nur, WAS Claude gerade tut. Über MCP kann Claude aktiv sagen:
"Ich brauche eine Entscheidung von dir", auch ohne Freigabe-Dialog.

Einrichten (Bridge muss laufen):
    claude mcp add agent-light -- python -m agent_light.mcp_server
"""
from __future__ import annotations

import os
import time
from pathlib import Path

import httpx
from mcp.server.mcpserver import MCPServer

from .__main__ import load_env

BRIDGE = os.environ.get("AGENT_LIGHT_URL", "http://localhost:8787")
SOURCE = "agent:mcp"
ALLOWED = {"working": "agent_working", "done": "agent_done", "waiting": "agent_waiting"}
MIN_GAP_S = 2.0  # Schutz: der Agent soll das Licht nicht im Sekundentakt flackern lassen

_last_call = 0.0


def _headers() -> dict:
    token = os.environ.get("AGENT_LIGHT_TOKEN", "")
    return {"Authorization": f"Bearer {token}"} if token else {}


def _rate_limited() -> bool:
    global _last_call
    now = time.monotonic()
    if now - _last_call < MIN_GAP_S:
        return True
    _last_call = now
    return False


def set_status(status: str, note: str = "", client: httpx.Client | None = None) -> str:
    if status not in ALLOWED:
        return f"Unbekannter Status. Erlaubt: {', '.join(ALLOWED)}"
    if _rate_limited():
        return "Zu schnell hintereinander, Licht nicht geändert."
    c = client or httpx.Client(timeout=3)
    r = c.post(f"{BRIDGE}/events", headers=_headers(),
               json={"source": SOURCE, "state": ALLOWED[status], "detail": note[:200]})
    r.raise_for_status()
    return f"Licht zeigt jetzt: {r.json()['light']}"


def get_light(client: httpx.Client | None = None) -> str:
    c = client or httpx.Client(timeout=3)
    r = c.get(f"{BRIDGE}/state", headers=_headers())
    r.raise_for_status()
    s = r.json()
    light = s["frame"]["light"]["state"]
    others = ", ".join(f"{x['source']}={x['state']}" for x in s["sources"]) or "keine"
    return f"Licht: {light}. Aktive Quellen: {others}"


server = MCPServer("agent-light", instructions=(
    "Steuert eine Status-LED neben dem Monitor des Nutzers. Nutze request_attention nur, "
    "wenn du wirklich eine Entscheidung oder Information vom Menschen brauchst."))


@server.tool(description="Ruft den Menschen: LED blitzt lila, bis er reagiert. Mit kurzem Grund.")
def request_attention(reason: str) -> str:
    return set_status("waiting", reason)


@server.tool(description="Setzt den eigenen Status auf 'working' oder 'done'.")
def report_status(status: str, note: str = "") -> str:
    if status == "waiting":
        return "Für 'waiting' bitte request_attention mit Grund verwenden."
    return set_status(status, note)


@server.tool(description="Liest, was die LED gerade zeigt und welche Agents/Builds aktiv sind.")
def light_state() -> str:
    return get_light()


if __name__ == "__main__":
    load_env(str(Path(__file__).resolve().parents[1] / ".env"))   # Token der Bridge, für light_state
    server.run("stdio")
