from fastapi.testclient import TestClient

from agent_light import mcp_server
from agent_light.engine import Engine
from agent_light.server import create_app


def bridge_client():
    # Echte Bridge-App, aber ohne Netzwerk: TestClient spricht direkt mit ihr
    return TestClient(create_app(Engine(), token="", tick_s=0, provider=None, repos=[]),
                      base_url=mcp_server.BRIDGE)


def test_request_attention_turns_light_lila(monkeypatch):
    c = bridge_client()
    monkeypatch.setattr(mcp_server, "_last_call", 0.0)
    out = mcp_server.set_status("waiting", "Welche Farbe für Fehler?", client=c)
    assert "agent_waiting" in out
    assert "agent:mcp=agent_waiting" in mcp_server.get_light(client=c)


def test_rate_limit_and_validation(monkeypatch):
    c = bridge_client()
    monkeypatch.setattr(mcp_server, "_last_call", 0.0)
    assert "Unbekannter" in mcp_server.set_status("party", client=c)
    mcp_server.set_status("working", client=c)
    assert "Zu schnell" in mcp_server.set_status("done", client=c)


def test_tools_registered():
    import asyncio
    names = {t.name for t in asyncio.run(mcp_server.server.list_tools())}
    assert {"request_attention", "report_status", "light_state"} <= names
