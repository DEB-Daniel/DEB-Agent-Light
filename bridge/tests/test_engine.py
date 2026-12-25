from agent_light.engine import Engine


class Clock:
    def __init__(self): self.t = 1000.0
    def __call__(self): return self.t


def mk():
    c = Clock()
    return Engine(clock=c), c


def test_idle_by_default():
    e, _ = mk()
    assert e.frame()["light"]["state"] == "idle"


def test_waiting_beats_everything():
    e, c = mk()
    e.set("ci:repo", "ci_failed")
    e.set("agent:a", "agent_working")
    c.t += 1
    e.set("agent:b", "agent_waiting")
    f = e.frame()
    assert f["light"]["state"] == "agent_waiting"
    assert f["light"]["color"] == "#8B2BE2"
    assert f["zones"]["ci"]["state"] == "ci_failed"
    assert [a["state"] for a in f["agents"]] == ["agent_working", "agent_waiting"]
    assert f["sound"] == "chirp"


def test_ttl_expires_done():
    e, c = mk()
    e.set("agent:a", "agent_done")
    assert e.frame()["light"]["state"] == "agent_done"
    c.t += 9
    assert e.frame()["light"]["state"] == "idle"


def test_failed_build_stays_until_next_build():
    t = [0.0]
    e = Engine(clock=lambda: t[0])
    e.set("ci:a/b", "ci_failed")
    t[0] = 24 * 3600
    assert e.frame()["light"]["state"] == "ci_failed"


def test_same_priority_newest_wins():
    e, c = mk()
    e.set("ci:repo", "ci_passed")
    c.t += 1
    e.set("agent:a", "agent_done")
    assert e.frame()["reason"].startswith("agent:a")


