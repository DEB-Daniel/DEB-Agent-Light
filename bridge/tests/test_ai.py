import asyncio
import json

from fastapi.testclient import TestClient

from agent_light.ai.analysis import analyze
from agent_light.ai.logprep import extract
from agent_light.ai.providers import Fake
from agent_light.engine import Engine
from agent_light.server import create_app

LOG = "\n".join(
    [f"2026-12-05T10:00:{i:02d}.0000000Z \x1b[32mok\x1b[0m step {i}" for i in range(50)]
    + ["2026-12-05T10:01:00.0000000Z FAILED tests/test_math.py::test_add - assert 3 == 4",
       "E       assert 3 == 4"]
    + [f"noise {i}" for i in range(20)])

GOOD = json.dumps({"category": "test_failure", "confidence": 0.9, "summary": "test_add rechnet falsch.",
                   "root_cause": "add() gibt a+b-1 zurück.", "failing_test": "tests/test_math.py::test_add",
                   "suspected_files": ["src/math.py"], "fix_suggestion": "add() korrigieren.", "is_flaky": False})


def test_extract_keeps_error_drops_noise():
    out = extract(LOG)
    assert "FAILED tests/test_math.py::test_add" in out
    assert "\x1b[" not in out and "2026-12-05T" not in out
    assert "step 0" not in out
    assert len(out.splitlines()) < 20


def test_analyze_retries_on_bad_json():
    p = Fake(["Sorry, kein JSON", "```json\n" + GOOD + "\n```"])
    a = asyncio.run(analyze(p, LOG, "CI @ main"))
    assert a.category == "test_failure" and a.failing_test.endswith("test_add")
    assert len(p.calls) == 2 and "ungültig" in p.calls[1]


def test_analyze_gives_up_gracefully():
    a = asyncio.run(analyze(Fake(["x", "y"]), LOG))
    assert a.category == "unknown" and a.confidence == 0


def test_flaky_category_sets_flag():
    a = asyncio.run(analyze(Fake([GOOD.replace("test_failure", "flaky")]), LOG))
    assert a.is_flaky


def test_analyze_endpoint_sets_light_and_history():
    fake = Fake([GOOD, GOOD.replace("test_failure", "flaky")])
    c = TestClient(create_app(Engine(), token="", tick_s=0, provider=fake, repos=[]))
    r = c.post("/analyze", json={"log": LOG, "repo": "linus/proj"})
    assert r.json()["category"] == "test_failure"
    assert c.get("/state").json()["frame"]["light"]["state"] == "ci_failed"
    c.post("/analyze", json={"log": LOG, "repo": "linus/proj"})
    assert "test_add" in fake.calls[1]          # Verlauf landet im zweiten Prompt
    assert c.get("/state").json()["frame"]["light"]["state"] == "ci_failed"  # wackelnd ist auch rot


def test_analyze_without_provider():
    c = TestClient(create_app(Engine(), token="", tick_s=0, provider=None, repos=[]))
    assert c.post("/analyze", json={"log": "x"}).status_code == 503


def test_late_analysis_does_not_override_newer_build():
    from agent_light.server import Analyst
    e = Engine()
    e.set("ci:linus/proj", "ci_running")          # neuer Build läuft schon
    an = Analyst(e, Fake([GOOD]))
    asyncio.run(an.handle("linus/proj", LOG, "", still_current=lambda: False))
    assert e.frame()["light"]["state"] == "ci_running"


def test_rules_give_hint_to_model():
    from agent_light.ai import hints
    log = "ModuleNotFoundError: No module named 'requests'"
    assert hints.find(log)[0][0] == "dependency"
    p = Fake([GOOD])
    asyncio.run(analyze(p, log))
    assert "Hinweise aus Regeln" in p.calls[0] and "dependency" in p.calls[0]


def test_no_hint_for_plain_test_failure():
    p = Fake([GOOD])
    asyncio.run(analyze(p, LOG))
    assert "Hinweise aus Regeln" not in p.calls[0]


def test_failing_test_filled_from_log():
    a = asyncio.run(analyze(Fake([GOOD.replace('"tests/test_math.py::test_add"', "null")]), LOG))
    assert a.failing_test == "test_add"


def test_rule_used_when_model_fails():
    a = asyncio.run(analyze(Fake(["x", "y"]), "Error: No space left on device"))
    assert a.category == "infra" and 0 < a.confidence < 0.5


def test_rule_used_when_model_unreachable():
    import httpx

    class Down:
        name = "down"

        async def complete(self, *a):
            raise httpx.ConnectError("Ollama aus")

    a = asyncio.run(analyze(Down(), "ModuleNotFoundError: No module named 'x'"))
    assert a.category == "dependency" and "nicht erreichbar" in a.root_cause


def test_gemini_fragt_aktuelles_modell_ohne_temperature(monkeypatch):
    import httpx

    from agent_light.ai.providers import Gemini

    gesendet = {}

    def antwort(request):
        gesendet["url"], gesendet["body"] = str(request.url), json.loads(request.content)
        return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": GOOD}]}}]})

    echt = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **k: echt(transport=httpx.MockTransport(antwort), **k))
    monkeypatch.setenv("GEMINI_API_KEY", "test")
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    assert asyncio.run(Gemini().complete("s", "p", {})) == GOOD
    assert "/models/gemini-3.5-flash-lite:generateContent" in gesendet["url"]
    assert gesendet["body"]["generationConfig"] == {"responseMimeType": "application/json"}
