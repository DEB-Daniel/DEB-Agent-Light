import json

from fastapi.testclient import TestClient

from agent_light import install_hooks as ih
from agent_light.engine import Engine
from agent_light.server import create_app
from agent_light.sources import codex_hooks


def test_codex_events_map_to_states():
    st = lambda ev: codex_hooks.to_state({"hook_event_name": ev})  # noqa: E731
    assert st("UserPromptSubmit") == ("agent_working", True)
    assert st("PermissionRequest") == ("agent_waiting", True)
    assert st("Stop") == ("agent_done", True)
    assert st("Interrupt") == (None, True)        # selbst gestoppt: niemand wartet
    assert st("SessionEnd") == (None, True)
    assert st("PreModelRequest") == (None, False)   # kommt sehr oft, ändert nichts


def test_codex_hook_endpoint_sets_own_source():
    eng = Engine()
    c = TestClient(create_app(eng, token="", tick_s=0, provider=None, repos=[]), base_url="http://localhost:8787")
    # So schickt Codex PermissionRequest (Felder laut Doku, gekürzt)
    ev = {"hook_event_name": "PermissionRequest", "session_id": "c0dex123-abc", "cwd": "/home/linus/open-plot",
          "model": "gpt-5", "turn_id": "t1", "tool_name": "Bash", "tool_input": {"command": "pytest"}}
    r = c.post("/hooks/codex", json=ev)
    assert r.status_code == 200 and r.content == b""
    assert eng.snapshot()[0]["source"].startswith("agent:codex")
    assert eng.snapshot()[0]["detail"] == "open-plot"
    assert eng.frame()["light"]["state"] == "agent_waiting"


def test_codex_command_works_in_every_shell():
    h = ih.codex_hook("http://localhost:9000/hooks/claude", python="/usr/bin/python3")
    assert h["command"].startswith('"/usr/bin/python3" "') and h["command"].endswith('"http://127.0.0.1:9000/hooks/codex"')
    assert h["timeout"] <= 3                     # SessionEnd und Interrupt erlauben höchstens 3 s
    # Windows: kein Anführungszeichen am Anfang, sonst scheitert PowerShell
    assert ih.codex_hook(python=r"C:\py\python.exe")["commandWindows"].startswith("C:\\py\\python.exe \"")
    assert ih.codex_hook(python=r"C:\Users\Max Muster\python.exe")["commandWindows"].startswith('py -3 "')


def test_codex_install_keeps_foreign_and_does_not_touch_gemini(tmp_path, monkeypatch):
    mine = {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "say fertig"}]}]}}
    s, n = ih.install(mine, codex=True)
    assert n == len(codex_hooks.EVENTS) and "/hooks/codex" in s["hooks"]["Stop"][1]["hooks"][0]["command"]
    assert ih.install(s, codex=True)[1] == 0
    assert ih.remove(s, gemini=True)[1] == 0      # Gemini-Austragen lässt Codex-Hooks in Ruhe
    back, removed = ih.remove(s, codex=True)
    assert removed == n and back == mine
    # Ziel: $CODEX_HOME/hooks.json bzw. Projekt/.codex/hooks.json
    monkeypatch.setenv("CODEX_HOME", str(tmp_path / "ch"))
    ih.main(["--codex"])
    assert "PermissionRequest" in json.loads((tmp_path / "ch" / "hooks.json").read_text(encoding="utf-8"))["hooks"]
    ih.main(["--codex", "--project", str(tmp_path)])
    assert (tmp_path / ".codex" / "hooks.json").exists()
