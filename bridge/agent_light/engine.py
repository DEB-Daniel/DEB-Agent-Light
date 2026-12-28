"""Statusmaschine: hält den Zustand jeder Quelle und berechnet daraus das Licht.

Eine Quelle ist z.B. "agent:<session_id>" oder "ci:<owner/repo>".
Pro Quelle gibt es genau einen aktuellen Zustand. Der ganze Ring zeigt den Zustand
mit der höchsten Priorität über alle Quellen (bei gleicher Prio: der neueste).
"""
from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass, field

from .states import LOOKS, light_dict

LIMIT_ONCE_S = 1800   # das Nutzungslimit gilt für alle Sitzungen zugleich: nur einmal zeigen, nicht je Sitzung


@dataclass
class Entry:
    source: str
    state: str
    since: float
    detail: str = ""


@dataclass
class Engine:
    clock: Callable[[], float] = time.monotonic
    entries: dict[str, Entry] = field(default_factory=dict)
    seq: int = 0
    limit_at: float | None = None           # wann das Nutzungslimit zuletzt gezeigt wurde
    dim: Callable[[], float] = lambda: 1.0  # Helligkeit/Nachtmodus aus settings.py

    # ---------- Eingänge ----------
    def set(self, source: str, state: str, detail: str = "") -> None:
        if state not in LOOKS:
            raise ValueError(f"unbekannter Zustand: {state}")
        if state == "idle":
            self.entries.pop(source, None)
            return
        if state == "agent_limit":
            if self.limit_at is not None and self.clock() - self.limit_at < LIMIT_ONCE_S:
                self.entries.pop(source, None)
                return
            self.limit_at = self.clock()
        old = self.entries.get(source)
        if not detail and old:  # z. B. Stop-Event ohne cwd: Projektname behalten
            detail = old.detail
        self.entries[source] = Entry(source, state, self.clock(), detail)

    def clear(self, source: str) -> None:
        self.entries.pop(source, None)

    def reset(self) -> None:
        """Alles vergessen, z. B. wenn eine Sitzung hart beendet wurde und das Lila hängen bleibt."""
        self.entries.clear()
        self.limit_at = None

    # ---------- Auswertung ----------
    def _expire(self) -> None:
        now = self.clock()
        for src, e in list(self.entries.items()):
            ttl = LOOKS[e.state].ttl_s
            if ttl is not None and now - e.since > ttl:
                del self.entries[src]

    def _ranked(self, kind: str | None = None) -> list[Entry]:
        self._expire()
        es = [e for e in self.entries.values() if kind is None or LOOKS[e.state].kind == kind]
        return sorted(es, key=lambda e: (LOOKS[e.state].priority, e.since), reverse=True)

    def frame(self, bump: bool = True) -> dict:
        if bump:
            self.seq += 1
        ranked = self._ranked()
        top = ranked[0] if ranked else None
        light = light_dict(top.state if top else "idle")
        light["brightness"] = round(light["brightness"] * self.dim(), 3)
        return {
            "v": 1, "type": "frame", "seq": self.seq,
            "light": light,
            "sound": LOOKS[top.state].sound if top else "none",
            "reason": (f"{top.source}: {top.detail}" if top and top.detail
                       else (top.source if top else "")),
        }

    def snapshot(self) -> list[dict]:
        self._expire()
        return [{"source": e.source, "state": e.state, "detail": e.detail,
                 "age_s": round(self.clock() - e.since, 1)}
                for e in self._ranked()]
