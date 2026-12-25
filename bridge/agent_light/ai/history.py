"""Verlauf der Build-Fehler, dauerhaft in SQLite.

Damit erkennt die KI "flaky" Tests auch über Neustarts hinweg:
Derselbe Test fiel schon öfter durch, ohne dass sich der Code geändert hat.
"""
from __future__ import annotations

import sqlite3
import time


class History:
    def __init__(self, path: str = "agent_light.sqlite"):
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.execute(
            "CREATE TABLE IF NOT EXISTS failures ("
            " ts REAL, repo TEXT, category TEXT, failing_test TEXT, summary TEXT)")

    def add(self, repo: str, category: str, failing_test: str | None, summary: str) -> None:
        self.db.execute("INSERT INTO failures VALUES (?,?,?,?,?)",
                        (time.time(), repo, category, failing_test or "", summary))
        self.db.commit()

    def recent(self, repo: str, limit: int = 10) -> list[dict]:
        rows = self.db.execute(
            "SELECT category, failing_test, summary FROM failures WHERE repo=? ORDER BY ts DESC LIMIT ?",
            (repo, limit)).fetchall()
        return [{"category": c, "failing_test": t or None, "summary": s} for c, t, s in reversed(rows)]

    def as_text(self, repo: str) -> str:
        return "\n".join(f"- {h['category']}: {h['failing_test'] or '?'} ({h['summary']})"
                         for h in self.recent(repo))
