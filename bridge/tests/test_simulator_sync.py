"""Der Simulator trägt eine Kopie der Lichtsprache, damit er auch ohne Bridge läuft.
Dieser Test passt auf, dass beide nie auseinanderlaufen."""
import json
import re
from pathlib import Path

from agent_light import demo
from agent_light.states import LOOKS

HTML = (Path(__file__).resolve().parents[2] / "simulator" / "index.html").read_text(encoding="utf-8")


def block(name):
    return json.loads(re.search(rf'<script id="{name}" type="application/json">(.*?)</script>', HTML, re.S).group(1))


def test_looks_match_bridge():
    looks = block("looks")
    assert set(looks) == set(LOOKS)
    for k, v in LOOKS.items():
        for field in ("priority", "color", "anim", "period_ms", "brightness", "ttl_s", "kind", "sound"):
            assert looks[k][field] == getattr(v, field), (k, field)


def test_story_matches_demo():
    assert [tuple(s) for s in block("story")] == [tuple(s) for s in demo.STORY]
