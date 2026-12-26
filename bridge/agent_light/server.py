"""HTTP/WebSocket-Server der Bridge.

Endpunkte
  POST /hooks/claude   rohes Claude-Code-Hook-JSON (/hooks/codex, /hooks/antigravity und /hooks/gemini für die anderen)
  POST /events         generisches Event {"source","state","detail"} (z.B. aus Skripten/CI)
  POST /demo           Messe-Demo abspielen
  POST /reset          Licht zurücksetzen (alle Zustände vergessen)
  POST /analyze        CI-Log per KI analysieren (Demo/Eval)
  GET  /state          aktueller Frame + alle Quellen (Debug)
  GET  /devices        gekoppelte und wartende Geräte; POST /devices/allow, /devices/forget
  WS   /ws             Geräte und Simulator: bekommen Frames, schicken hello
  GET  /einstellen     Einstellseite fürs Handy; GET/PUT /settings, GET /settings/qr (settings_page.py)
  GET  /               Web-Simulator
"""
from __future__ import annotations

import asyncio
import hmac
import json
import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path
from urllib.parse import urlparse

from fastapi import FastAPI, Header, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, JSONResponse, Response
from pydantic import BaseModel

from . import demo, discovery, settings_page, sinks_serial
from .ai import providers
from .ai.analysis import Analysis, analyze
from .ai.history import History
from .engine import Engine
from .pairing import Pairing
from .settings import Settings
from .sources import antigravity_hooks, claude_hooks, cloud, codex_hooks, gemini_hooks
from .sources.github_poll import GitHubPoller, Run, fetch_failed_log

log_ = logging.getLogger("agent_light")
SIM_DIR = Path(__file__).resolve().parents[2] / "simulator"
FONT_DIR = Path(__file__).resolve().parents[2] / "docs" / "site" / "fonts"  # D-DIN für den Simulator


def is_local(host: str) -> bool:
    return host in ("127.0.0.1", "::1", "localhost")


def _hostname(host_header: str) -> str:
    return urlparse(f"//{host_header}").hostname or ""


class Utf8JSON(JSONResponse):
    """Mit charset, damit z. B. Windows PowerShell 5.1 Umlaute richtig zeigt."""
    media_type = "application/json; charset=utf-8"


class EventIn(BaseModel):
    source: str
    state: str
    detail: str = ""


class DeviceIn(BaseModel):
    device: str


class AnalyzeIn(BaseModel):
    log: str
    repo: str = "manual/test"
    meta: str = ""


class Analyst:
    """Verbindet KI-Analyse, Licht und Verlauf (Flaky-Gedächtnis). Die Erklärung steht danach im Simulator."""

    def __init__(self, engine: Engine, provider, history: History | None = None):
        self.engine, self.provider = engine, provider
        self.history = history or History(":memory:")
        self.last: dict | None = None

    async def handle(self, repo: str, log: str, meta: str,
                     still_current=lambda: True) -> Analysis | None:
        if not self.provider:
            return None
        try:
            a = await analyze(self.provider, log, meta, self.history.as_text(repo))
        except Exception as e:
            log_.warning("KI-Analyse fehlgeschlagen: %s", e)
            return None
        self.history.add(repo, a.category, a.failing_test, a.summary)
        self.last = {"repo": repo, **a.model_dump()}
        if still_current():  # inzwischen neuer Build? Dann Licht nicht mehr anfassen
            self.engine.set(f"ci:{repo}", "ci_failed", a.summary)  # auch ein wackelnder Test ist erst mal rot
        return a


class Hub:
    """Verteilt Frames an alle verbundenen Geräte, aber nur bei Änderung."""

    def __init__(self, engine: Engine):
        self.engine = engine
        self.clients: set[WebSocket] = set()
        self.devices: dict[object, dict] = {}   # WebSocket oder USB-Lampe -> Angaben des Geräts
        self._last: str = ""

    def _frame_key(self, f: dict) -> str:
        return json.dumps({k: v for k, v in f.items() if k != "seq"}, sort_keys=True)

    async def _send(self, ws: WebSocket, msg: str) -> None:
        try:  # ein hängendes Gerät darf die Bridge nicht blockieren
            await asyncio.wait_for(ws.send_text(msg), timeout=1)
        except Exception:
            self.clients.discard(ws)
            self.devices.pop(ws, None)
            # schließen, sonst hält der Ping/Pong das Gerät "verbunden", ohne dass Frames kommen
            asyncio.create_task(self._close(ws))

    @staticmethod
    async def _close(ws: WebSocket) -> None:
        try:
            await asyncio.wait_for(ws.close(code=1011), timeout=1)
        except Exception:
            pass

    async def push(self, force: bool = False) -> dict:
        f = self.engine.frame()
        key = self._frame_key(f)
        if force or key != self._last:
            self._last = key
            msg = json.dumps(f)
            await asyncio.gather(*(self._send(ws, msg) for ws in list(self.clients)))
        return f


def _own_page(origin: str) -> bool:
    """Kein Origin (curl, Skripte) oder eine Seite von diesem PC."""
    return not origin or urlparse(origin).hostname in ("localhost", "127.0.0.1", "::1")


def create_app(engine: Engine | None = None, token: str | None = None,
               tick_s: float = 0.5, provider="env", repos: list[str] | None = None,
               pairing: Pairing | None = None, announce_port: int | None = None,
               serial_port: str = "off", settings: Settings | None = None,
               cloud_topic: str = "") -> FastAPI:
    engine = engine or Engine()
    settings = settings or Settings(os.environ.get("AGENT_LIGHT_SETTINGS") or None)
    engine.dim = settings.factor
    token = token if token is not None else os.environ.get("AGENT_LIGHT_TOKEN", "")
    hub = Hub(engine)
    pairing = pairing or Pairing(os.environ.get("AGENT_LIGHT_DEVICES") or None)
    if provider == "env":
        provider = providers.from_env()
    gh_token = os.environ.get("GITHUB_TOKEN", "")
    analyst = Analyst(engine, provider, History(os.environ.get("AGENT_LIGHT_DB", ":memory:")))
    if repos is None:
        repos = [r.strip() for r in os.environ.get("AGENT_LIGHT_REPOS", "").split(",") if r.strip()]

    async def on_failure(run: Run):
        if not analyst.provider:
            return
        try:
            text = await fetch_failed_log(run, gh_token)
        except Exception as e:
            log_.warning("Logs von %s nicht abrufbar: %s", run.repo, e)
            return
        await analyst.handle(run.repo, text, f"{run.name} @ {run.branch} ({run.sha})",
                             # gleicher Run und noch angezeigt
                             still_current=lambda: poller._seen.get(run.repo, (None,))[0] == run.id
                             and f"ci:{run.repo}" in engine.entries)
        await hub.push()

    poller = GitHubPoller(repos, engine.set, on_failure, gh_token,
                          interval_s=30 if gh_token else 90 * max(1, len(repos)),
                          branch=os.environ.get("AGENT_LIGHT_BRANCH", ""))

    async def ticker():
        n = 0
        while True:
            await asyncio.sleep(tick_s)
            n += 1
            # Ablauf von TTLs sichtbar machen, alle ~10 s ein Lebenszeichen fürs Gerät
            await hub.push(force=n % max(1, int(10 / tick_s)) == 0)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        tasks = [asyncio.create_task(ticker())] if tick_s > 0 else []
        if repos:
            tasks.append(asyncio.create_task(poller.run_forever()))
        if serial_port and serial_port != "off":
            tasks.append(asyncio.create_task(sinks_serial.SerialLamp(hub, serial_port).run_forever()))
        if cloud_topic:
            server = os.environ.get("AGENT_LIGHT_NTFY_SERVER") or "https://ntfy.sh"
            tasks.append(asyncio.create_task(cloud.CloudListener(engine, hub.push, cloud_topic, server).run_forever()))
        stop_announce = None

        async def announce():
            nonlocal stop_announce
            await discovery.wait_for_network()
            stop_announce = await discovery.announce(announce_port)

        if announce_port:   # im Hintergrund, damit Lampe und Seite nicht aufs Netz warten
            tasks.append(asyncio.create_task(announce()))
        yield
        for t in tasks:
            t.cancel()
        if stop_announce:
            await stop_announce()

    app = FastAPI(title="Agent Light Bridge", lifespan=lifespan, default_response_class=Utf8JSON)
    app.state.engine, app.state.hub, app.state.analyst = engine, hub, analyst

    def from_this_pc(request: Request) -> bool:
        return (is_local(request.client.host if request.client else "")
                and is_local(_hostname(request.headers.get("host", "")))
                and _own_page(request.headers.get("origin", "")))

    def check(auth: str | None, request: Request | None = None):
        if not token:
            return
        # Vom eigenen PC (Claude-Hooks, eigene Skripte) braucht es kein Token. Das Token schützt
        # nur gegen andere Geräte im WLAN. So muss niemand das Token in seine Shell exportieren.
        # Zusätzlich muss der Host-Header localhost sein: sonst könnte eine fremde Webseite per
        # DNS-Rebinding über den Browser auf diesem PC die Bridge steuern. Aus demselben Grund
        # zählt eine Anfrage nicht als lokal, wenn sie von einer fremden Seite kommt (Origin).
        if request is not None and from_this_pc(request):
            return
        if not hmac.compare_digest((auth or "").encode(), f"Bearer {token}".encode()):
            raise HTTPException(401, "falsches oder fehlendes Token")

    ended: dict[str, float] = {}   # Quellen, die gerade aufgehört haben (siehe claude_hooks.apply)

    @app.post("/hooks/{tool}")
    async def agent_hook(tool: str, payload: dict, request: Request, authorization: str | None = Header(None)):
        check(authorization, request)
        mapper = {"claude": claude_hooks, "gemini": gemini_hooks, "codex": codex_hooks,
                  "antigravity": antigravity_hooks}.get(tool)
        if mapper is None:
            raise HTTPException(404, "unbekannter Agent")
        if mapper is antigravity_hooks:
            payload = mapper.normalize(payload)
        state, known = mapper.to_state(payload)
        if known:
            claude_hooks.apply(engine, payload, tool, state, ended)
            await hub.push()
        # Wichtig: leerer Body. Claude Code wertet einen JSON-Body als Hook-Entscheidung
        # aus; wir wollen Claude nur beobachten, nie beeinflussen.
        return Response(status_code=200)

    @app.post("/shutdown")
    async def shutdown(request: Request, authorization: str | None = Header(None)):
        """Bridge beenden (stop.bat). Mit Autostart läuft sie ohne Fenster, das man schließen könnte."""
        check(authorization, request)
        stop = getattr(app.state, "stop", None)
        if stop is None:
            raise HTTPException(501, "nicht über agent-light gestartet")
        stop()
        return {"ok": True}

    @app.post("/events")
    async def event(ev: EventIn, request: Request, authorization: str | None = Header(None)):
        check(authorization, request)
        try:
            engine.set(ev.source, ev.state, ev.detail)
        except ValueError as e:
            raise HTTPException(422, str(e)) from e
        f = await hub.push()
        return {"ok": True, "light": f["light"]["state"]}

    demo_task: dict = {}

    @app.post("/demo")
    async def start_demo(request: Request, speed: float = 1.0, authorization: str | None = Header(None)):
        """Spielt die Messe-Demo ab (läuft im Hintergrund, ca. 30 s)."""
        check(authorization, request)
        t = demo_task.get("t")
        if t and not t.done():  # nochmal geklickt: von vorn, wie im Browser-Modus
            t.cancel()
        for src in (demo.AGENT, demo.CI):  # alte Demo-Reste weg, sonst verdeckt z. B. ein rotes Build alles
            engine.clear(src)
        demo_task["t"] = asyncio.create_task(demo.play(engine.set, hub.push, max(0.1, speed)))
        return {"ok": True, "running": True, "steps": len(demo.STORY)}

    @app.post("/reset")
    async def reset(request: Request, authorization: str | None = Header(None)):
        """Licht zurücksetzen, z. B. wenn Claude hart beendet wurde und das Lila stehen bleibt."""
        check(authorization, request)
        t = demo_task.get("t")
        if t and not t.done():
            t.cancel()
        engine.reset()
        f = await hub.push()
        return {"ok": True, "light": f["light"]["state"]}

    @app.post("/analyze")
    async def analyze_log(body: AnalyzeIn, request: Request, authorization: str | None = Header(None)):
        """Log direkt analysieren (Demo ohne GitHub, Eval-Skript)."""
        check(authorization, request)
        if not analyst.provider:
            raise HTTPException(503, "keine KI konfiguriert (AGENT_LIGHT_LLM)")
        a = await analyst.handle(body.repo, body.log, body.meta)
        await hub.push()
        if a is None:
            raise HTTPException(502, "KI nicht erreichbar")
        return a.model_dump()

    @app.get("/state")
    async def state(authorization: str | None = Header(None)):
        check(authorization)  # Debug-Daten (KI-Analysen) nur mit Token
        return {"frame": engine.frame(bump=False), "sources": engine.snapshot(),
                "devices": list(hub.devices.values()), "last_analysis": analyst.last}

    warned: set[str] = set()  # jedes wartende Gerät nur einmal im Log melden

    @app.websocket("/ws")
    async def ws(sock: WebSocket):
        # Simulator im Browser auf diesem PC: ohne Token, aber nur von der eigenen Seite (Origin),
        # damit fremde Webseiten nicht mithören.
        origin = sock.headers.get("origin", "")
        local_page = is_local(sock.client.host if sock.client else "") and _own_page(origin)
        q = sock.query_params
        ok = (not token or local_page
              or hmac.compare_digest(q.get("token", "").encode(), token.encode()))
        if not ok and q.get("device"):  # im Browser geflashtes Gerät: per Klick koppeln
            ok = pairing.check(q["device"], q.get("key", ""), sock.client.host if sock.client else "")
            if not ok and q["device"] not in warned:
                warned.add(q["device"])
                log_.warning("Neue Lampe %s möchte sich verbinden: im Simulator auf „Erlauben“ klicken",
                             q["device"])
            if not ok:
                await sock.close(code=4403)
                return
        if not ok:
            await sock.close(code=4401)
            return
        await sock.accept()
        hub.clients.add(sock)
        await sock.send_text(json.dumps(engine.frame()))
        try:
            while True:
                try:
                    msg = json.loads(await sock.receive_text())
                except (json.JSONDecodeError, KeyError):
                    continue
                if not isinstance(msg, dict):
                    continue
                if msg.get("type") == "hello":
                    hub.devices[sock] = {k: msg.get(k) for k in ("device", "id", "fw", "leds", "mode")}
        except WebSocketDisconnect:
            pass
        finally:
            hub.clients.discard(sock)
            hub.devices.pop(sock, None)

    @app.get("/devices")
    async def devices(request: Request, authorization: str | None = Header(None)):
        check(authorization, request)
        return {**pairing.overview(), "connected": list(hub.devices.values())}

    @app.post("/devices/allow")
    async def allow(body: DeviceIn, request: Request, authorization: str | None = Header(None)):
        check(authorization, request)
        if not pairing.allow(body.device):
            raise HTTPException(404, "kein wartendes Gerät mit diesem Namen")
        return {"ok": True}

    @app.post("/devices/forget")
    async def forget(body: DeviceIn, request: Request, authorization: str | None = Header(None)):
        check(authorization, request)
        pairing.forget(body.device)
        return {"ok": True}

    settings_page.add_routes(app, settings, token, from_this_pc, hub.push)

    @app.get("/")
    async def index():
        return FileResponse(SIM_DIR / "index.html")

    @app.get("/fonts/{name}")
    async def font(name: str):
        f = FONT_DIR / name
        if f.suffix != ".otf" or f.parent != FONT_DIR or not f.is_file():
            raise HTTPException(404)
        return FileResponse(f, media_type="font/otf")

    return app
