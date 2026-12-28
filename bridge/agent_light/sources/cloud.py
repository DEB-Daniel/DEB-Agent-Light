"""Cloud-Sitzungen: holt ihre Zustände bei ntfy ab. Der PC fragt dort nach, von außen kommt niemand auf den PC.

Nachrichten haben genau die Form "<arbeitet|wartet|fertig|limit|frei|aus> <8 Hexziffern>", alles andere wird ignoriert.
"frei" beendet nur das Limit. Die Cloud bestellt es beim Erreichen des Limits für den Zeitpunkt, an dem es endet.
Den Gegenpart in der Cloud macht cloud_hook.py.

    python -m agent_light.sources.cloud    # geheimen Kanal, Plugin und Anleitung für die Cloud anlegen
"""
from __future__ import annotations

import asyncio
import json
import logging
import re
import secrets
import time
import zipfile
from pathlib import Path

import httpx

from .. import cloud_hook

log = logging.getLogger("agent_light")
FORM = re.compile(r"(arbeitet|wartet|fertig|limit|frei|aus) ([0-9a-f]{8})")
STATES = {"arbeitet": "agent_working", "wartet": "agent_waiting", "fertig": "agent_done",
          "limit": "agent_limit", "aus": "idle"}
MAX_SOURCES = 50      # falls jemand den Kanal errät und flutet
CATCH_UP = "5h"       # nach dem Start nachlesen, was noch gilt (so lange leuchtet das Limit höchstens)
BRIDGE = Path(__file__).resolve().parents[2]


def apply(engine, msg: dict, now: float | None = None) -> bool:
    """Eine ntfy-Nachricht eintragen. True, wenn sie gültig war."""
    m = FORM.fullmatch(str(msg.get("message", ""))) if msg.get("event") == "message" else None
    if not m:
        return False
    src = f"agent:cloud:{m[2]}"
    if src not in engine.entries and sum(s.startswith("agent:cloud:") for s in engine.entries) >= MAX_SOURCES:
        return False
    age = min(max(0.0, (time.time() if now is None else now) - float(msg.get("time") or 0)), 86400)
    if m[1] == "frei":
        if src in engine.entries and engine.entries[src].state == "agent_limit":
            engine.clear(src)
        return True
    if m[1] == "limit":
        engine.limit(src, "Cloud")
    else:
        engine.set(src, STATES[m[1]], "Cloud")
    if m[1] == "fertig":
        engine.limit_over(engine.clock() - age)
    if src in engine.entries:   # nachgeholte Nachrichten sind schon älter und laufen entsprechend früher ab
        engine.entries[src].since -= age
    return True


class CloudListener:
    def __init__(self, engine, on_change, topic: str, server: str = "https://ntfy.sh", client=None):
        self.engine, self.on_change = engine, on_change
        self.url = f"{server.rstrip('/')}/{topic}/json"
        self.client = client or httpx.AsyncClient(timeout=httpx.Timeout(15, read=120))
        self.since = CATCH_UP
        self.warned = False
        logging.getLogger("httpx").setLevel(logging.WARNING)   # sonst stünde der Kanalname im Log

    async def listen(self) -> None:
        async with self.client.stream("GET", self.url, params={"since": self.since}) as r:
            if r.status_code != 200:
                raise ConnectionError(f"Status {r.status_code}")
            if self.warned:
                log.warning("Cloud-Meldungen kommen wieder an.")
            self.warned = False
            async for line in r.aiter_lines():
                try:
                    msg = json.loads(line)
                except ValueError:
                    continue
                if isinstance(msg, dict) and msg.get("event") == "message":
                    self.since = str(msg.get("id") or self.since)
                    if apply(self.engine, msg):
                        await self.on_change()

    async def run_forever(self) -> None:
        wait = 5
        while True:
            started = time.monotonic()
            try:
                await self.listen()
            except (httpx.HTTPError, OSError) as e:
                if not self.warned:   # einmal melden, ohne Adresse: der Kanalname ist geheim
                    log.warning("Cloud-Meldungen gerade nicht erreichbar (%s), versuche es weiter.",
                                e if isinstance(e, ConnectionError) else type(e).__name__)
                self.warned = True
            wait = 5 if time.monotonic() - started > 60 else min(wait * 2, 300)
            await asyncio.sleep(wait)


GUIDE = """Agent Light: Cloud-Sitzungen mit der Lampe verbinden
Diese Datei enthält den geheimen Kanalnamen. Nicht weitergeben, nicht in ein Repo legen.

A) Auf claude.ai/code die Cloud-Umgebung öffnen, die auch das Projekt nutzt, und eintragen:

1) Environment variables (Zeile ergänzen):
AGENT_LIGHT_NTFY_TOPIC={topic}

2) Network access: nur nötig, wenn dort "Limited" steht. Dann bei "Allowed domains"
   eine Zeile ergänzen und den Rest so lassen:
ntfy.sh

Speichern.

B) Auf https://claude.ai/customize/plugins "Add" und dann "Upload plugin" wählen und diese Datei hochladen:
{plugin}

Beides gilt für neue Threads. Im Plugin steht kein Kanalname. Ohne die Variable aus A) tut es nichts.
Fragen, die nur im Text stehen (ohne Auswahlkarte), erkennt die Lampe nicht.
Abschalten: die Einträge wieder löschen und das Plugin entfernen.
"""
PLUGIN = {"name": "agent-light-cloud", "version": "1.2.1",
          "description": "Meldet den Zustand von Claude-Cloud-Sitzungen an die Lampe Agent Light. "
                         "Ohne die Variable AGENT_LIGHT_NTFY_TOPIC tut es nichts."}
# Das Plugin lädt auch auf dem eigenen PC. Dort fehlt die Variable, und der Hook endet sofort.
COMMAND = '[ -z "$AGENT_LIGHT_NTFY_TOPIC" ] || python3 "${CLAUDE_PLUGIN_ROOT}/cloud_hook.py" || true'


def build_plugin(folder: Path = BRIDGE) -> Path:
    """Packt cloud_hook.py als Claude-Code-Plugin. Projekt-Threads laden Hooks weder aus Repos noch vom PC."""
    hooks = {}
    for ev, matcher in cloud_hook.EVENTS.items():
        entry = {"hooks": [{"type": "command", "timeout": 8, "command": COMMAND}]}
        hooks[ev] = [{"matcher": matcher, **entry} if matcher else entry]
    path = folder / "agent-light-cloud.zip"
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(".claude-plugin/plugin.json", json.dumps(PLUGIN, indent=2, ensure_ascii=False))
        z.writestr("hooks/hooks.json", json.dumps({"hooks": hooks}, indent=2))
        z.writestr("cloud_hook.py", Path(cloud_hook.__file__).read_text(encoding="utf-8"))
    return path


def setup(folder: Path = BRIDGE) -> Path:
    env, guide = folder / ".env", folder / "cloud-einrichtung.txt"
    lines = env.read_text(encoding="utf-8").splitlines() if env.exists() else []
    found = [m[1] for ln in lines if (m := re.match(r"AGENT_LIGHT_NTFY_TOPIC=([-\w]{16,64})", ln.strip()))]
    topic = found[0] if found else "al-" + secrets.token_hex(20)
    if not found:
        lines = [ln for ln in lines if not ln.strip().startswith("AGENT_LIGHT_NTFY_TOPIC=")]
        env.write_text("\n".join([*lines, f"AGENT_LIGHT_NTFY_TOPIC={topic}"]) + "\n", encoding="utf-8")
    guide.write_text(GUIDE.format(topic=topic, plugin=build_plugin(folder)), encoding="utf-8")
    return guide


if __name__ == "__main__":
    print(f"Kanal angelegt. Was du in der Cloud einträgst, steht in: {setup()}")
    print("Danach die Bridge neu starten.")
