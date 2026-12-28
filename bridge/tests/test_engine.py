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
    assert "zones" not in f and "agents" not in f  # ganzer Ring, keine Hälften mehr
    assert f["sound"] == "chirp"


def test_ttl_expires_done():
    e, c = mk()
    e.set("agent:a", "agent_done")
    assert e.frame()["light"]["state"] == "agent_done"
    c.t += 9
    assert e.frame()["light"]["state"] == "idle"


def test_nothing_shouts_forever():
    """Alter roter Build oder abgeschossenes Terminal: irgendwann zeigt die Lampe wieder den Rest."""
    e, c = mk()
    e.set("ci:a/b", "ci_failed")
    e.set("agent:tot", "agent_waiting")
    c.t += 14 * 60
    assert any(x["state"] == "ci_failed" for x in e.snapshot())
    c.t += 3 * 3600
    e.set("agent:b", "agent_working")
    assert e.frame()["light"]["state"] == "agent_working"


def test_done_is_visible_while_others_work():
    e, c = mk()
    e.set("agent:a", "agent_done")
    e.set("agent:b", "agent_working")
    e.set("ci:x", "ci_running")
    assert e.frame()["light"]["state"] == "agent_done"
    c.t += 9
    assert e.frame()["light"]["state"] == "ci_running"


def test_same_priority_newest_wins():
    e, c = mk()
    e.set("ci:repo", "ci_passed")
    c.t += 1
    e.set("agent:a", "agent_done")
    assert e.frame()["reason"].startswith("agent:a")




def test_reset_forgets_everything():
    e, _ = mk()
    e.set("agent:a", "agent_waiting")
    e.set("ci:repo", "ci_failed")
    e.reset()
    assert e.frame()["light"]["state"] == "idle"


def test_limit_glows_until_it_is_free():
    e, c = mk()
    e.set("agent:a", "agent_working")
    e.limit("agent:b")                      # Ende unbekannt
    e.limit("agent:c", ends_in=1000)        # gilt für alle mit
    light = e.frame()["light"]
    assert (light["state"], light["anim"], light["brightness"]) == ("agent_limit", "solid", 0.2)
    e.set("agent:d", "agent_waiting")       # eine Frage geht vor
    assert e.frame()["light"]["state"] == "agent_waiting"
    e.clear("agent:d")
    c.t += 999
    assert e.frame()["light"]["state"] == "agent_limit"
    c.t += 1
    assert e.frame()["light"]["state"] == "agent_working"   # von selbst weiter mit dem echten Zustand


def test_limit_without_known_end():
    e, c = mk()
    e.limit("agent:a")
    c.t += 100
    e.limit_over()                          # war beim Limit schon unterwegs
    assert e.frame()["light"]["state"] == "agent_limit"
    c.t += 300
    e.limit_over()
    assert e.frame()["light"]["state"] == "idle"
    e.limit("agent:a")
    c.t += 18001
    assert e.frame()["light"]["state"] == "idle"
