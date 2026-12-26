"""Antigravity CLI (Gemini mit Google-Konto): Felder laut https://antigravity.google/docs/hooks."""
import json
import re

from fastapi.testclient import TestClient

from agent_light import gemini_relay
from agent_light import install_hooks as ih
from agent_light.engine import Engine
from agent_light.server import create_app
from agent_light.sources.antigravity_hooks import normalize, to_state


def state(**p):
    return to_state(normalize({"conversationId": "c1", **p}))[0]


def test_states():
    assert state(hookEventName="PreInvocation", invocationNum=0) == "agent_working"
    assert state(hookEventName="PreToolUse", toolCall={"name": "run_command"}) == "agent_working"
    assert state(hookEventName="PreToolUse", toolCall={"name": "ask_question"}) == "agent_waiting"
    assert state(hookEventName="StatusLine") == "agent_waiting"
    assert state(hookEventName="Stop", terminationReason="NO_TOOL_CALL") == "agent_done"
    assert state(hookEventName="Stop", terminationReason="ERROR") == "agent_waiting"
    assert state(hookEventName="Stop", terminationReason="USER_CANCELED") is None
    assert state(hookEventName="Stop", conversationId="kind", rootConversationId="c1") is None


def test_events_reach_the_light():
    eng = Engine()
    client = TestClient(create_app(eng, token="", provider=None, repos=[]))

    def send(**p):
        r = client.post("/hooks/antigravity", json={"conversationId": "c1", "workspacePaths": ["/tmp/x"], **p})
        assert r.status_code == 200
        return [s for s in client.get("/state").json()["sources"] if "antigravity" in s["source"]]
    assert send(hookEventName="PreInvocation", invocationNum=0)[0]["state"] == "agent_working"
    assert send(hookEventName="StatusLine")[0]["state"] == "agent_waiting"
    assert send(hookEventName="PostToolUse", toolCall={"name": "run_command"})[0]["state"] == "agent_working"
    assert send(hookEventName="Stop", terminationReason="NO_TOOL_CALL")[0]["state"] == "agent_done"


def test_install_keeps_foreign_hooks_and_statusline(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(ih.Path, "home", lambda: tmp_path)
    hooks = tmp_path / ".gemini" / "config" / "hooks.json"
    settings = tmp_path / ".gemini" / "antigravity-cli" / "settings.json"
    for f, content in ((hooks, {"mein": {"Stop": []}}), (settings, {"statusLine": {"command": "meine"}})):
        f.parent.mkdir(parents=True)
        f.write_text(json.dumps(content), encoding="utf-8")
    ih.main(["--antigravity"])
    assert set(json.loads(hooks.read_text(encoding="utf-8"))) == {"mein", "agent-light"}
    assert json.loads(settings.read_text(encoding="utf-8")) == {"statusLine": {"command": "meine"}}
    assert "eigene Statuszeile" in capsys.readouterr().out
    ih.main(["--antigravity", "--remove"])
    assert json.loads(hooks.read_text(encoding="utf-8")) == {"mein": {"Stop": []}}


def test_statusline_is_added_and_removed():
    s, n = ih.statusline_install({"theme": "dark"})
    assert n == 1 and s["statusLine"]["stack_with_default"] and ih.statusline_install(s)[1] == 0
    assert ih.statusline_remove(s) == ({"theme": "dark"}, 1)


def test_statusline_never_forwards_the_mail_address(monkeypatch, capsys):
    sent = []
    monkeypatch.setattr(gemini_relay, "send", lambda url, data: sent.append(data))
    p = {"conversation_id": "c1", "cwd": "/x", "email": "ich@example.com"}
    gemini_relay.statusline("u", json.dumps(p).encode())
    assert sent == []                                    # keine offene Frage: nichts senden
    gemini_relay.statusline("u", json.dumps({**p, "tool_confirmation_pending": True}).encode())
    assert len(sent) == 1 and b"example.com" not in sent[0]
    assert "Agent Light" in capsys.readouterr().out


def test_finds_installed_tools(tmp_path, monkeypatch):
    monkeypatch.delenv("CODEX_HOME", raising=False)
    assert ih.found(tmp_path, which=lambda c: None) == []
    (tmp_path / ".codex").mkdir()
    (tmp_path / ".gemini" / "antigravity-cli").mkdir(parents=True)
    assert ih.found(tmp_path, which=lambda c: None) == ["codex", "antigravity"]
    assert ih.found(tmp_path, which=lambda c: c if c == "claude" else None)[0] == "claude"


def test_windows_command_has_no_quoted_program():
    cmd = ih.antigravity_command(python=r"C:\venv\python.exe", windows=True)
    assert cmd.startswith(r"C:\venv\python.exe ") and re.search(r'"http://127\.0\.0\.1:8787/hooks/antigravity"$', cmd)
