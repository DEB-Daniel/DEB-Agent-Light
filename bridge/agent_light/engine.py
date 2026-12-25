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


@dataclass
class Entry:
    source: str
    state: str
    since: float
    detail: str = ""
    acked: bool = False


@dataclass
class Engine:
    clock: Callable[[], float] = time.monotonic
    entries: dict[str, Entry] = field(default_factory=dict)
    seq: int = 0

    # ---------- Eingänge ----------
    def set(self, source: str, state: str, detail: str = "") -> None:
        if state not in LOOKS:
            raise ValueError(f"unbekannter Zustand: {state}")
        if state == "idle":
            self.entries.pop(source, None)
            return
        old = self.entries.get(source)
        if not detail and old:  # z. B. Stop-Event ohne cwd: Projektname behalten
            detail = old.detail
        self.entries[source] = Entry(source, state, self.clock(), detail)

    def clear(self, source: str) -> None:
        self.entries.pop(source, None)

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
        agent = self._ranked("agent")
        ci = self._ranked("ci")
        agents = sorted(agent, key=lambda e: e.source)  # gleiche Filter wie light/zones
        sound = "none"
        if top and not top.acked:
            sound = LOOKS[top.state].sound
        return {
            "v": 1, "type": "frame", "seq": self.seq,
            "light": light,
            "zones": {"agent": light_dict(agent[0].state if agent else "idle"),
                      "ci": light_dict(ci[0].state if ci else "idle")},
            "agents": [light_dict(e.state) for e in agents],
            "sound": sound,
            "reason": (f"{top.source}: {top.detail}" if top and top.detail
                       else (top.source if top else "")),
        }

    def snapshot(self) -> list[dict]:
        self._expire()
        return [{"source": e.source, "state": e.state, "detail": e.detail,
                 "age_s": round(self.clock() - e.since, 1), "acked": e.acked}
                for e in self._ranked()]
