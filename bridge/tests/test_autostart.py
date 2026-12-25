"""Autostart, Beenden ohne Fenster und Schutz vor einer zweiten Bridge."""
from pathlib import Path

from fastapi.testclient import TestClient

import agent_light.__main__ as entry
from agent_light import autostart
from agent_light.server import create_app


def test_paths():
    assert autostart.pythonw("C:/x/.venv/Scripts/python.exe").name == "pythonw.exe"
    assert autostart.link_path("C:/a").parts[-2:] == ("Startup", "Agent Light.lnk")
    assert (autostart.BRIDGE / "agent_light" / "__main__.py").exists()


def test_shutdown_needs_token_from_outside_and_stops():
    app = create_app(token="geheim", tick_s=0, repos=[], provider=None)
    stopped = []
    app.state.stop = lambda: stopped.append(1)
    outside = TestClient(app, client=("192.168.1.9", 1234))
    assert outside.post("/shutdown").status_code == 401 and not stopped
    local = TestClient(app, base_url="http://127.0.0.1:8787", client=("127.0.0.1", 1234))
    assert local.post("/shutdown", headers={"Origin": "https://fremd.example"}).status_code == 401 and not stopped
    assert local.post("/shutdown").status_code == 200 and stopped


def test_second_start_only_opens_the_simulator(monkeypatch):
    monkeypatch.chdir(Path.cwd())
    monkeypatch.setenv("AGENT_LIGHT_TOKEN", "x")
    monkeypatch.setattr(entry, "already_running", lambda port: True)
    opened = []
    monkeypatch.setattr(entry.webbrowser, "open", opened.append)
    monkeypatch.setattr(entry.sys, "argv", ["agent-light", "--open"])
    monkeypatch.setattr(entry.uvicorn, "Server", lambda *a: 1 / 0)
    entry.main()
    assert opened
