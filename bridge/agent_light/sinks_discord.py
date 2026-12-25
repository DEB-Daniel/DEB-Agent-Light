"""Discord-Webhook: kostenlos, kein Bot nötig. URL in DISCORD_WEBHOOK_URL (nie committen!)."""
from __future__ import annotations

import httpx

COLORS = {"flaky": 0xFF7A00, "unknown": 0x9D99A6}
RED = 0xFF1E1E


def embed(analysis, repo: str, run_url: str, meta: str) -> dict:
    a = analysis
    fields = [{"name": "Ursache", "value": a.root_cause[:1024] or "–"},
              {"name": "Nächster Schritt", "value": a.fix_suggestion[:1024] or "–"}]
    if a.failing_test:
        fields.append({"name": "Test", "value": f"`{a.failing_test[:200]}`", "inline": True})
    if a.suspected_files:
        fields.append({"name": "Dateien", "value": "\n".join(f"`{f}`" for f in a.suspected_files[:5]),
                       "inline": True})
    fields.append({"name": "Kategorie", "value": f"{a.category} · {round(a.confidence * 100)} %",
                   "inline": True})
    return {"username": "Agent Light", "embeds": [{
        "title": f"{'🟠 Flaky' if a.is_flaky else '🔴 Build rot'}: {repo}"[:256],
        "url": run_url or None, "description": a.summary[:4096], "fields": fields,
        "color": COLORS.get("flaky" if a.is_flaky else a.category, RED),
        "footer": {"text": meta[:2048]}}]}


async def post(webhook_url: str, payload: dict) -> bool:
    async with httpx.AsyncClient(timeout=10) as c:
        r = await c.post(webhook_url, json=payload)
        return r.status_code < 300
