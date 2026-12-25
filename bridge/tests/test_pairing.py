import os

import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect as Gone

from agent_light.__main__ import ensure_token
from agent_light.engine import Engine
from agent_light.pairing import Pairing
from agent_light.server import create_app

KEY = "k" * 32


def test_pairing_remembers_only_allowed_key(tmp_path):
    f = tmp_path / "devices.json"
    p = Pairing(str(f))
    assert not p.check("agent-light-ab12", KEY, "192.168.1.9")
    assert p.overview()["pending"] == [{"device": "agent-light-ab12", "ip": "192.168.1.9", "code": "KKKK",
                                     "rekey": False, "conflict": False}]
    assert p.allow("agent-light-ab12")
    assert p.check("agent-light-ab12", KEY)
    assert not p.check("agent-light-ab12", "x" * 32)          # anderer Schlüssel: nein
    assert Pairing(str(f)).check("agent-light-ab12", KEY)     # überlebt Neustart
    assert KEY not in f.read_text()                            # nur Hash gespeichert


def test_short_keys_are_rejected():
    assert not Pairing().check("dev", "kurz")
    assert Pairing().overview()["pending"] == []


def test_device_pairing_over_websocket():
    app = create_app(Engine(), token="geheim", tick_s=0, provider=None, repos=[], pairing=Pairing())
    esp = TestClient(app, client=("192.168.1.50", 4000))
    pc = TestClient(app, client=("127.0.0.1", 5000), base_url="http://localhost:8787")
    url = f"/ws?device=agent-light-ab12&key={KEY}"
    with pytest.raises(Gone) as e, esp.websocket_connect(url) as ws:
        ws.receive_text()
    assert e.value.code == 4403
    assert pc.get("/devices").json()["pending"][0]["device"] == "agent-light-ab12"
    assert esp.post("/devices/allow", json={"device": "agent-light-ab12"}).status_code == 401  # nur vom PC
    assert pc.post("/devices/allow", json={"device": "agent-light-ab12"}).json() == {"ok": True}
    with esp.websocket_connect(url) as ws:
        assert "light" in ws.receive_text()


def test_ensure_token_writes_env_once(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("AGENT_LIGHT_TOKEN", raising=False)
    (tmp_path / ".env").write_text("AGENT_LIGHT_TOKEN=\nOLLAMA_MODEL=qwen2.5:3b\n", encoding="utf-8")
    t = ensure_token()
    env = (tmp_path / ".env").read_text(encoding="utf-8")
    assert len(t) == 16 and f"AGENT_LIGHT_TOKEN={t}" in env and "OLLAMA_MODEL=qwen2.5:3b" in env
    assert env.count("AGENT_LIGHT_TOKEN=") == 1
    assert ensure_token() == t and os.environ["AGENT_LIGHT_TOKEN"] == t


def test_pending_is_capped_and_expires():
    t = [0.0]
    p = Pairing(clock=lambda: t[0])
    for i in range(8):
        p.check(f"dev{i}", KEY)
    assert len(p.overview()["pending"]) == 5
    t[0] = 601
    p.check("neu", KEY)
    assert [x["device"] for x in p.overview()["pending"]] == ["neu"]


def test_reflashed_device_can_be_paired_again():
    p = Pairing()
    p.check("dev", KEY)
    p.allow("dev")
    new = "n" * 32
    assert not p.check("dev", new)
    pend = p.overview()["pending"][0]
    assert pend["rekey"] and pend["code"] == "NNNN" and not pend["conflict"]
    assert p.allow("dev") and p.check("dev", new) and not p.check("dev", KEY)


def test_second_device_with_same_name_blocks_allow():
    p = Pairing()
    p.check("dev", KEY)
    p.check("dev", "a" * 32)                      # Angreifer mit gleichem Namen
    assert p.overview()["pending"][0]["conflict"]
    assert not p.allow("dev")
    p.forget("dev")
    assert p.overview()["pending"] == []


def test_localhost_bypass_needs_localhost_host_header():
    app = create_app(Engine(), token="geheim", tick_s=0, provider=None, repos=[], pairing=Pairing())
    rebound = TestClient(app, client=("127.0.0.1", 5000), base_url="http://evil.example")
    assert rebound.get("/devices").status_code == 401
    pc = TestClient(app, client=("127.0.0.1", 5000), base_url="http://localhost:8787")
    assert pc.get("/devices").status_code == 200
