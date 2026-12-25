"""Messe-Demo: spielt eine kleine Geschichte ab, ganz ohne Claude Code und GitHub.

Agent arbeitet -> fragt dich -> arbeitet weiter -> Build läuft -> Build rot
(KI erklärt) -> Fix -> Build grün -> Agent fertig.
"""
from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable

AGENT, CI = "agent:demo", "ci:demo/agent-light"

# (Sekunden warten danach, Quelle, Zustand, Text)
STORY: list[tuple[float, str, str, str]] = [
    (3, AGENT, "agent_working", "Claude schreibt einen Test"),
    (5, AGENT, "agent_waiting", "Claude möchte `pytest` ausführen. Erlauben?"),
    (2, AGENT, "agent_working", "Claude pusht den Branch"),
    (4, CI, "ci_running", "GitHub Actions läuft"),
    (6, CI, "ci_failed", "KI: test_add erwartet 4, bekommt 3. Fehler in add()."),
    (3, AGENT, "agent_working", "Claude behebt add()"),
    (4, CI, "ci_running", "GitHub Actions läuft erneut"),
    (3, CI, "ci_passed", "Alle Tests grün"),
    (3, AGENT, "agent_done", "Fertig"),
]


async def play(set_state: Callable[[str, str, str], None], push: Callable[[], Awaitable[object]],
               speed: float = 1.0) -> None:
    for wait, src, state, text in STORY:
        set_state(src, state, text)
        await push()
        await asyncio.sleep(wait / speed)
