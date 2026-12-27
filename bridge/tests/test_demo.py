import asyncio

from fastapi.testclient import TestClient

from agent_light import demo
from agent_light.engine import Engine
from agent_light.server import create_app


def test_story_tells_the_whole_arc():
    states = [s[2] for s in demo.STORY]
    for must in ["agent_working", "agent_waiting", "ci_running", "ci_failed", "ci_passed", "agent_done"]:
        assert must in states
    assert states.index("agent_waiting") < states.index("ci_failed") < states.index("ci_passed")


def test_play_drives_engine():
    e, seen = Engine(), []

    async def push():
        seen.append(e.frame()["light"]["state"])

    asyncio.run(demo.play(e.set, push, speed=100))   # schneller wäre zu fein für die Windows-Uhr (15 ms)
    assert seen[1] == "agent_waiting"
    assert "ci_failed" in seen and seen[-1] == "agent_done"


def test_every_visible_step_is_on_top():
    """Was die Demo erzählt, muss die Lampe auch zeigen (Schritte mit 0 s laufen nur im Hintergrund)."""
    e, seen = Engine(), []

    async def push():
        seen.append(e.frame()["light"]["state"])

    asyncio.run(demo.play(e.set, push, speed=100))   # schneller wäre zu fein für die Windows-Uhr (15 ms)
    for (wait, _src, state, _text), shown in zip(demo.STORY, seen, strict=True):
        if wait:
            assert shown == state


def test_demo_endpoint():
    c = TestClient(create_app(Engine(), token="", tick_s=0, provider=None, repos=[]))
    assert c.post("/demo?speed=1000").json()["steps"] == len(demo.STORY)
