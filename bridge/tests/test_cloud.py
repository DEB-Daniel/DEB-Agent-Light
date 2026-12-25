"""Cloud-Sitzungen: der Hook in der Cloud, die Nachricht über ntfy und der Empfang in der Bridge."""
import asyncio
import json
import time

import httpx

from agent_light import cloud_hook
from agent_light.engine import Engine
from agent_light.sources import cloud


def run(monkeypatch, tmp_path, *events):
    """Spielt Hook-Ereignisse durch und gibt zurück, was verschickt würde."""
    monkeypatch.setattr(cloud_hook, "HOME", tmp_path)
    sent = []
    for e in events:
        e = {"session_id": "geheime-sitzung", **e}
        cloud_hook.report(e["session_id"], lambda st, e=e: cloud_hook.step(st, e),
                          sender=lambda word, nr: sent.append((word, nr)) or True)
    return sent


def ev(name, **kw):
    return {"hook_event_name": name, **kw}


def words(sent):
    return [w for w, _ in sent]


def test_normal_turn_sends_only_changes(monkeypatch, tmp_path):
    sent = run(monkeypatch, tmp_path, ev("UserPromptSubmit", prompt="geheimer Text"),
               ev("PostToolUse", tool_name="Bash"), ev("PostToolUse", tool_name="Read"),
               ev("PermissionRequest", tool_name="Bash"),
               ev("PostToolUse", tool_name="Bash"), ev("Stop"), ev("SessionEnd"))
    assert words(sent) == ["arbeitet", "wartet", "arbeitet", "fertig", "aus"]
    assert len({nr for _, nr in sent}) == 1
    assert all(cloud.FORM.fullmatch(f"{w} {nr}") for w, nr in sent)


def test_open_card_keeps_waiting_until_you_write(monkeypatch, tmp_path):
    card = ev("PreToolUse", tool_name="mcp__x__request_decision")
    sent = run(monkeypatch, tmp_path, ev("UserPromptSubmit", prompt="los"), card,
               ev("PostToolUse", tool_name="Bash"), ev("Stop"),
               ev("UserPromptSubmit", prompt='<wake><message trust="relay">CI grün</message></wake>'), ev("Stop"))
    assert words(sent) == ["arbeitet", "wartet"]
    sent = run(monkeypatch, tmp_path, ev("UserPromptSubmit", prompt='<wake><message trust="principal">ja'), ev("Stop"))
    assert words(sent) == ["arbeitet", "fertig"]


def test_subagents_only_count_when_they_need_you(monkeypatch, tmp_path):
    sent = run(monkeypatch, tmp_path, ev("PostToolUse", tool_name="Bash", agent_id="a1"),
               ev("PermissionRequest", tool_name="Bash", agent_id="a1"))
    assert words(sent) == ["wartet"]


def test_failed_send_is_retried(monkeypatch, tmp_path):
    monkeypatch.setattr(cloud_hook, "HOME", tmp_path)
    assert cloud_hook.report("s", lambda st: "wartet", sender=lambda w, n: False) is None
    assert cloud_hook.report("s", lambda st: "wartet", sender=lambda w, n: True) == "wartet"


def test_no_topic_no_request(monkeypatch):
    monkeypatch.delenv("AGENT_LIGHT_NTFY_TOPIC", raising=False)
    monkeypatch.setattr(cloud_hook.subprocess, "run", lambda *a, **k: 1 / 0)
    assert cloud_hook.send("wartet", "00000000") is False


def test_install_keeps_foreign_hooks_and_is_repeatable(tmp_path):
    path = tmp_path / ".claude" / "settings.json"
    path.parent.mkdir()
    foreign = {"hooks": [{"type": "command", "command": "~/.claude/stop-hook.sh"}]}
    path.write_text(json.dumps({"model": "x", "hooks": {"Stop": [foreign]}}))
    cloud_hook.install(tmp_path)
    cloud_hook.install(tmp_path)
    s = json.loads(path.read_text())
    assert s["model"] == "x" and s["hooks"]["Stop"][0] == foreign and len(s["hooks"]["Stop"]) == 2
    assert set(s["hooks"]) == set(cloud_hook.EVENTS)
    assert (tmp_path / ".agent-light" / "cloud_hook.py").exists()


def test_bridge_accepts_only_the_exact_form():
    e = Engine()
    for bad in ("wartet", "wartet 3fa9c1d2 mehr", "kaputt 3fa9c1d2", "wartet 3FA9C1D2", "wartet 3fa9c1d2\n"):
        assert not cloud.apply(e, {"event": "message", "message": bad, "time": time.time()})
    assert not e.entries
    assert cloud.apply(e, {"event": "message", "message": "wartet 3fa9c1d2", "time": time.time()})
    assert e.frame()["light"]["state"] == "agent_waiting"
    cloud.apply(e, {"event": "message", "message": "aus 3fa9c1d2", "time": time.time()})
    assert not e.entries


def test_old_messages_expire_earlier_and_flood_is_capped():
    e = Engine()
    cloud.apply(e, {"event": "message", "message": "fertig 00000001", "time": time.time() - 60})
    assert e.frame()["light"]["state"] == "idle"
    for i in range(80):
        cloud.apply(e, {"event": "message", "message": f"wartet {i:08x}", "time": time.time()})
    assert len(e.entries) == cloud.MAX_SOURCES


def test_listener_reads_stream_and_resumes(caplog):
    seen = []

    def handler(request):
        seen.append(request.url.params["since"])
        lines = [{"event": "open"},
                 {"event": "message", "id": "abc", "time": time.time(), "message": "wartet 3fa9c1d2"}]
        return httpx.Response(200, text="\n".join(map(json.dumps, lines)) + "\nkein json\n")

    async def go():
        e, pushes = Engine(), []

        async def push():
            pushes.append(1)
        client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
        c = cloud.CloudListener(e, push, "geheimer-kanal", client=client)
        with caplog.at_level("INFO"):
            await c.listen()
            await c.listen()
        assert e.frame()["light"]["state"] == "agent_waiting" and pushes
    asyncio.run(go())
    assert seen == ["2h", "abc"]
    assert "geheimer-kanal" not in caplog.text


def test_setup_keeps_env_and_topic(tmp_path):
    old = "AGENT_LIGHT_PORT=8787\nAGENT_LIGHT_NTFY_TOPIC=       # optional\n"
    (tmp_path / ".env").write_text(old, encoding="utf-8")
    first = cloud.setup(tmp_path).read_text(encoding="utf-8")
    env = (tmp_path / ".env").read_text(encoding="utf-8")
    assert env.startswith("AGENT_LIGHT_PORT=8787\n") and env.count("NTFY_TOPIC") == 1
    assert cloud.setup(tmp_path).read_text(encoding="utf-8") == first
