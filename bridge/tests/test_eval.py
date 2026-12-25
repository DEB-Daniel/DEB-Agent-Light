import asyncio
import json

from agent_light.ai.analysis import Analysis
from agent_light.ai.providers import Fake
from agent_light.eval.__main__ import load_cases, report, run

CATS = set(Analysis.model_fields["category"].annotation.__args__)


def test_cases_are_valid_and_cover_all_categories():
    cases = load_cases()
    assert len(cases) >= 15
    assert {c["expected"] for c in cases} == CATS - {"unknown"}


def test_eval_scores_a_perfect_fake_model():
    cases = load_cases()
    answers = [json.dumps({"category": c["expected"], "confidence": 1, "summary": "s", "root_cause": "r",
                           "fix_suggestion": "f"}) for c in cases]
    res = asyncio.run(run(Fake(answers)))
    assert res["hits"] == res["total"]
    assert "100 %" in report(res, "fake")
