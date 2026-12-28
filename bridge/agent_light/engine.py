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

LIMIT_LATE_S = 300   # so lange nach dem Limit können ältere Antworten noch eintrudeln


@dataclass
class Entry:
    source: str
    state: str
    since: float
    detail: str = ""
    ends: float | None = None   # nur Nutzungslimit: wann es wieder frei ist (None = unbekannt)


@dataclass
class Engine:
    clock: Callable[[], float] = time.monotonic
    entries: dict[str, Entry] = field(default_factory=dict)
    seq: int = 0
    dim: Callable[[], float] = lambda: 1.0  # Helligkeit/Nachtmodus aus settings.py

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

    def limit(self, source: str, detail: str = "", ends_in: float | None = None) -> None:
        """Nutzungslimit erreicht. Es gilt für alle Sitzungen: Kennt eine das Ende, gilt es für die anderen mit."""
        self._expire()
        known = [e.ends for e in self.entries.values() if e.state == "agent_limit" and e.ends is not None]
        self.set(source, "agent_limit", detail)
        ends = self.clock() + ends_in if ends_in is not None else max(known, default=None)
        for e in self.entries.values():
            if e.state == "agent_limit" and (e.source == source or e.ends is None):
                e.ends = ends

    def limit_over(self, at: float | None = None) -> None:
        """Eine Antwort wurde fertig: Das Limit ist weg, auch wenn die Lampe das Ende nicht kannte.
        Was kurz nach dem Limit noch fertig wird, war schon vorher unterwegs."""
        at = self.clock() if at is None else at
        for src, e in list(self.entries.items()):
            if e.state == "agent_limit" and at - e.since > LIMIT_LATE_S:
                del self.entries[src]

    def clear(self, source: str) -> None:
        self.entries.pop(source, None)

    def reset(self) -> None:
        """Alles vergessen, z. B. wenn eine Sitzung hart beendet wurde und das Lila hängen bleibt."""
        self.entries.clear()

    # ---------- Auswertung ----------
    def _expire(self) -> None:
        now = self.clock()
        for src, e in list(self.entries.items()):
            ttl = LOOKS[e.state].ttl_s
            if (now >= e.ends) if e.ends is not None else (ttl is not None and now - e.since > ttl):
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
