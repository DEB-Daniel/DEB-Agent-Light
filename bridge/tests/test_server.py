import json
import time

from fastapi.testclient import TestClient

from agent_light.engine import Engine
from agent_light.server import create_app


def client(token=""):
    return TestClient(create_app(Engine(), token=token, tick_s=0, provider=None, repos=[]))


def hook(c, ev, sid="abc12345xyz", **kw):
    r = c.post("/hooks/claude", json={"hook_event_name": ev, "session_id": sid,
                                      "cwd": "/home/linus/proj", **kw})
    assert r.content == b"" or r.status_code != 200   # Claude Code erwartet leeren Body
    return r


def light(c, auth=None):
    return c.get("/state", headers=auth or {}).json()["frame"]["light"]["state"]


def test_claude_hook_flow():
    c = client()
    for ev, want in [("UserPromptSubmit", "agent_working"), ("PermissionRequest", "agent_waiting"),
                     ("PostToolUse", "agent_working"), ("Stop", "agent_done"), ("SessionEnd", "idle")]:
        hook(c, ev)
        assert light(c) == want, ev


def test_question_and_abort():
    c = client()
    hook(c, "PreToolUse", tool_name="AskUserQuestion")
    assert light(c) == "agent_waiting"
    hook(c, "Interrupt", source="user")      # Esc: niemand wartet mehr
    assert light(c) == "idle"
    hook(c, "StopFailure", error="server_error")   # Abbruch: nachsehen
    assert light(c) == "agent_waiting"
    hook(c, "UserPromptSubmit")              # nächste Aufgabe löscht das Lila
    assert light(c) == "agent_working"


def test_usage_limit_glows_red_until_it_is_free(tmp_path):
    t = [0.0]
    e = Engine(clock=lambda: t[0])
    c = TestClient(create_app(e, token="", tick_s=0, provider=None, repos=[]))
    log = tmp_path / "sitzung.jsonl"
    log.write_text(json.dumps({"quotaLimits": {"resetsAt": int(time.time()) + 3600}}), encoding="utf-8")
    hook(c, "StopFailure", error="rate_limit", transcript_path=str(log))
    assert light(c) == "agent_limit"
    hook(c, "SessionEnd")                     # Fenster zu, Limit bleibt
    t[0] = 3500
    e.set("ci:repo", "ci_running")
    assert light(c) == "agent_limit"
    t[0] = 3601
    assert light(c) == "ci_running"           # von selbst weiter mit dem, was wirklich läuft
    hook(c, "StopFailure", error="billing_error")   # hier musst du etwas tun
    assert light(c) == "agent_waiting"


def test_reset_clears_stuck_light():
    """Claude hart beendet (kein SessionEnd): Lila bliebe stehen, Zurücksetzen hilft."""
    c = client()
    hook(c, "StopFailure")
    c.post("/events", json={"source": "ci:x", "state": "ci_failed"})
    assert c.post("/reset").json()["light"] == "idle"
    assert light(c) == "idle"


def test_late_pre_tool_use_does_not_hide_waiting():
    """Hintergrund-Hooks können sich überholen."""
    t = [0.0]
    c = TestClient(create_app(Engine(clock=lambda: t[0]), token="", tick_s=0, provider=None, repos=[]))
    hook(c, "PermissionRequest")
    hook(c, "PreToolUse", tool_name="Bash")
    assert light(c) == "agent_waiting"
    t[0] = 5
    hook(c, "PreToolUse", tool_name="Bash")
    assert light(c) == "agent_working"


def test_subagents_do_not_hide_each_other():
    c = client()
    hook(c, "SubagentStart", agent_id="a1")
    hook(c, "SubagentStart", agent_id="b2")
    hook(c, "PermissionRequest", agent_id="a1")
    hook(c, "PostToolUse", agent_id="b2")
    hook(c, "Notification", notification_type="permission_prompt")   # nennt keinen Unteragenten
    assert light(c) == "agent_waiting"
    hook(c, "PostToolUse", agent_id="a1")
    assert light(c) == "agent_working"            # beantwortet, die Meldung hat nichts hinterlassen
    hook(c, "SubagentStop", agent_id="a1")
    hook(c, "PermissionRequest", agent_id="b2")
    hook(c, "Interrupt")                          # Esc räumt auch die Unteragenten weg
    assert light(c) == "idle"


def test_finished_subagent_does_not_hide_the_main_agent():
    c = client()
    hook(c, "UserPromptSubmit")
    hook(c, "SubagentStart", agent_id="a1")
    hook(c, "SubagentStop", agent_id="a1")
    assert light(c) == "agent_working"            # der Hauptagent arbeitet weiter


def test_stragglers_after_stop_are_ignored():
    t = [0.0]
    c = TestClient(create_app(Engine(clock=lambda: t[0]), token="", tick_s=0, provider=None, repos=[]))
    hook(c, "Interrupt")
    hook(c, "PostToolUse")
    assert light(c) == "idle"
    hook(c, "UserPromptSubmit")                   # neue Aufgabe zählt sofort
    hook(c, "PreToolUse", tool_name="Bash")
    assert light(c) == "agent_working"
    hook(c, "Stop")
    t[0] = 2
    hook(c, "PostToolUse")                        # Hintergrundarbeit läuft wirklich weiter
    assert light(c) == "agent_working"


def test_notification_waiting():
    c = client()
    hook(c, "Notification", notification_type="auth_success", message="ok")
    assert light(c) == "idle"
    hook(c, "Notification", notification_type="idle_prompt", message="Claude is waiting for your input")
    assert light(c) == "idle"          # kommt nach "fertig", soll nicht dauerhaft rufen
    hook(c, "Notification", notification_type="permission_prompt", message="Claude needs your permission")
    assert light(c) == "agent_waiting"


def test_unknown_event_ignored():
    c = client()
    assert c.post("/hooks/claude", json={"hook_event_name": "Nope"}).status_code == 200
    assert light(c) == "idle"


def test_generic_event_and_validation():
    c = client()
    assert c.post("/events", json={"source": "ci:x", "state": "ci_running"}).json()["light"] == "ci_running"
    assert c.post("/events", json={"source": "ci:x", "state": "party"}).status_code == 422


def test_token_required():
    c = client(token="s3cret")
    assert hook(c, "Stop").status_code == 401
    r = c.post("/hooks/claude", json={"hook_event_name": "Stop", "session_id": "a"},
               headers={"Authorization": "Bearer s3cret"})
    assert r.status_code == 200
    assert c.get("/state").status_code == 401
    assert c.get("/state").status_code == 401


def test_websocket_frames():
    c = client()
    with c.websocket_connect("/ws") as ws:
        assert ws.receive_json()["light"]["state"] == "idle"
        ws.send_json({"v": 1, "type": "hello", "device": "esp32c3", "leds": 8, "mode": "single"})
        hook(c, "PermissionRequest")
        assert ws.receive_json()["light"]["state"] == "agent_waiting"
        ws.send_json([1])                                   # Müll darf die Verbindung nicht beenden
        hook(c, "Stop")
        assert ws.receive_json()["light"]["state"] == "agent_done"
        assert c.get("/state").json()["devices"][0]["device"] == "esp32c3"


def test_simulator_served():
    r = client().get("/")
    assert r.status_code == 200 and "Agent Light" in r.text


def test_json_has_utf8_charset():
    r = client().get("/state")
    assert r.headers["content-type"] == "application/json; charset=utf-8"


def test_stop_keeps_project_name():
    c = client()
    hook(c, "UserPromptSubmit")
    c.post("/hooks/claude", json={"hook_event_name": "Stop", "session_id": "abc12345xyz"})
    assert c.get("/state").json()["frame"]["reason"].endswith("proj")


def test_websocket_on_real_server():
    """TestClient braucht keine WebSocket-Bibliothek, uvicorn schon (Laptop-Test: /ws gab 404)."""
    import asyncio
    import socket

    import uvicorn
    import websockets

    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]

    async def run():
        server = uvicorn.Server(uvicorn.Config(
            create_app(Engine(), token="", tick_s=0, provider=None, repos=[]),
            host="127.0.0.1", port=port, log_level="warning"))
        task = asyncio.create_task(server.serve())
        while not server.started:
            await asyncio.sleep(0.05)
        try:
            async with websockets.connect(f"ws://127.0.0.1:{port}/ws") as ws:
                msg = json.loads(await asyncio.wait_for(ws.recv(), 5))
                assert "light" in msg
        finally:
            server.should_exit = True
            await task

    asyncio.run(run())


def test_non_ascii_token_is_rejected_cleanly():
    import pytest
    from starlette.websockets import WebSocketDisconnect as Gone

    c = client(token="geheim")
    with pytest.raises(Gone) as e, c.websocket_connect("/ws?token=geh%C3%A9im") as ws:
        ws.receive_text()
    assert e.value.code == 4401


def test_hub_closes_hanging_device():
    import asyncio

    from agent_light.server import Hub

    class Broken:
        closed = False

        async def send_text(self, msg):
            raise RuntimeError("hängt")

        async def close(self, code=1000):
            self.closed = True

    async def go():
        hub = Hub(Engine())
        ws = Broken()
        hub.clients.add(ws)
        await hub.push(force=True)
        await asyncio.sleep(0.01)
        return hub, ws
    hub, ws = asyncio.run(go())
    assert ws not in hub.clients and ws.closed


def test_local_hooks_need_no_token_but_lan_does():
    app = create_app(Engine(), token="geheim", tick_s=0, provider=None, repos=[])
    local = TestClient(app, client=("127.0.0.1", 5000), base_url="http://localhost:8787")
    lan = TestClient(app, client=("192.168.1.23", 5000))
    ev = {"hook_event_name": "PermissionRequest", "session_id": "abc12345", "cwd": "/x/proj"}
    assert local.post("/hooks/claude", json=ev).status_code == 200
    assert lan.post("/hooks/claude", json=ev).status_code == 401
    assert local.post("/events", json={"source": "s", "state": "ci_running"}).status_code == 200
    assert local.get("/state").status_code == 401   # Debug-Daten bleiben geschützt


def test_foreign_website_cannot_use_the_bridge():
    app = create_app(Engine(), token="geheim", tick_s=0, provider=None, repos=[])
    pc = TestClient(app, client=("127.0.0.1", 5000), base_url="http://localhost:8787")
    assert pc.post("/demo", headers={"origin": "https://boese.example"}).status_code == 401
    assert pc.post("/demo?speed=100", headers={"origin": "http://localhost:8787"}).status_code == 200


def test_local_simulator_ws_without_token_but_not_foreign_page():
    import pytest
    from starlette.websockets import WebSocketDisconnect as Gone

    app = create_app(Engine(), token="geheim", tick_s=0, provider=None, repos=[])
    local = TestClient(app, client=("127.0.0.1", 5000), base_url="http://localhost:8787")
    with local.websocket_connect("/ws", headers={"origin": "http://localhost:8787"}) as ws:
        assert "light" in json.loads(ws.receive_text())
    with pytest.raises(Gone), local.websocket_connect("/ws", headers={"origin": "https://boese.example"}) as ws:
        ws.receive_text()


def test_simulator_buttons_work_from_localhost_without_token():
    """Der Simulator schickt kein Token. Vom eigenen PC müssen alle Knöpfe gehen, aus dem WLAN nicht."""
    app = create_app(Engine(), token="geheim", tick_s=0, provider=None, repos=[])
    pc = TestClient(app, client=("127.0.0.1", 5000), base_url="http://localhost:8787")
    lan = TestClient(app, client=("192.168.1.23", 5000))
    for path, body in [("/demo?speed=100", None), ("/reset", None),
                       ("/events", {"source": "ci:x", "state": "ci_passed"})]:
        assert pc.post(path, json=body).status_code == 200, path
        assert lan.post(path, json=body).status_code == 401, path


def test_simulator_font_is_served():
    c = client()
    assert c.get("/fonts/D-DIN.otf").status_code == 200
    assert c.get("/fonts/..%2Fapp.js").status_code == 404
