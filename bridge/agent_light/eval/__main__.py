"""Eval: Wie gut erkennt die KI die Fehlerart? Vergleicht Modelle mit echten Zahlen.

    python -m agent_light.eval                    # Anbieter aus .env (Standard: Ollama)
    AGENT_LIGHT_LLM=gemini python -m agent_light.eval
"""
from __future__ import annotations

import asyncio
import json
import time
from pathlib import Path

from ..__main__ import load_env
from ..ai import providers
from ..ai.analysis import analyze

CASES = Path(__file__).parent / "cases"


def load_cases() -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(CASES.glob("*.json"))]


async def run(provider) -> dict:
    rows, hits = [], 0
    for c in load_cases():
        t = time.perf_counter()
        a = await analyze(provider, c["log"])
        ok = a.category == c["expected"]
        hits += ok
        rows.append((c["name"], c["expected"], a.category, ok, time.perf_counter() - t))
    return {"rows": rows, "hits": hits, "total": len(rows)}


def report(res: dict, name: str) -> str:
    lines = [f"Modell: {name}", "", f"{'Fall':<14}{'erwartet':<14}{'KI sagt':<14}ok   Zeit"]
    for n, exp, got, ok, s in res["rows"]:
        lines.append(f"{n:<14}{exp:<14}{got:<14}{'✓' if ok else '✗'}   {s:4.1f} s")
    pct = 100 * res["hits"] / max(1, res["total"])
    lines += ["", f"Treffer: {res['hits']} von {res['total']} ({pct:.0f} %)"]
    return "\n".join(lines)


def main() -> None:
    load_env(str(Path(__file__).resolve().parents[2] / ".env"))
    p = providers.from_env()
    if p is None:
        raise SystemExit("Keine KI konfiguriert (AGENT_LIGHT_LLM).")
    res = asyncio.run(run(p))
    print(report(res, f"{p.name} {getattr(p, 'model', '')}"))


if __name__ == "__main__":
    main()
