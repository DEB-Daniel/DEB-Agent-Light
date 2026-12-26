"""Autostart, Beenden ohne Fenster und Schutz vor einer zweiten Bridge."""
import asyncio
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import agent_light.__main__ as entry
from agent_light import autostart, discovery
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


@pytest.fixture
def windows(monkeypatch, tmp_path):
    """So tun, als wäre es Windows, ohne wirklich etwas einzurichten."""
    monkeypatch.setattr(autostart, "WINDOWS", True)
    monkeypatch.setenv("APPDATA", str(tmp_path))
    monkeypatch.setattr(autostart, "link_path", lambda appdata: tmp_path / "Agent Light.lnk")
    monkeypatch.setattr(autostart, "pythonw", lambda exe: tmp_path)
    (tmp_path / "Agent Light.lnk").write_text("alt")
    return tmp_path / "Agent Light.lnk"


def test_task_replaces_the_old_shortcut(windows, monkeypatch):
    calls = []
    monkeypatch.setattr(autostart, "powershell", lambda script, env=None: calls.append(script) or True)
    autostart.main([])
    assert calls == [autostart.TASK] and not windows.exists()


def test_shortcut_stays_when_the_task_is_refused(windows, monkeypatch):
    monkeypatch.setattr(autostart, "powershell", lambda script, env=None: script != autostart.TASK)
    autostart.main([])
    assert windows.exists()


def test_remove_deletes_task_and_shortcut(windows, monkeypatch):
    calls = []
    monkeypatch.setattr(autostart, "powershell", lambda script, env=None: calls.append(script) or True)
    autostart.main(["--remove"])
    assert calls == [autostart.UNTASK] and not windows.exists()


def test_announcement_waits_for_the_network(monkeypatch):
    ips = iter(["127.0.0.1", "127.0.0.1", "192.168.1.5"])
    monkeypatch.setattr(discovery, "local_ip", lambda: next(ips))
    asyncio.run(discovery.wait_for_network(0))
    assert next(ips, None) is None
