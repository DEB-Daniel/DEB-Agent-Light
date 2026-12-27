"""Übersetzt Codex-CLI-Hook-Events in Agent-Zustände.

Codex kennt (Stand 25.12.2026) wie Gemini nur Befehls-Hooks: Es startet ein Programm
und gibt ihm das Ereignis als JSON auf stdin. Dafür nutzen wir dasselbe Relay wie bei
Gemini (gemini_relay.py), es leitet an POST /hooks/codex weiter. Die Felder heißen wie
bei Claude (hook_event_name, session_id, cwd), auch die meisten Ereignisse. Darum gilt
dieselbe Lichtsprache: arbeitet = Lila läuft, fragt = Lila blitzt zweimal, fertig = Grün.
Doku: https://developers.openai.com/codex/hooks
"""
from __future__ import annotations

# Hook-Event -> neuer Zustand (None = Agent aus der Liste entfernen)
MAP: dict[str, str | None] = {
    "UserPromptSubmit": "agent_working",
    "PreToolUse": "agent_working",
    "PostToolUse": "agent_working",
    "SubagentStart": "agent_working",
    "SubagentStop": None,                  # Hilfsagent fertig, eigene Quelle weg (wie bei Claude)
    "PermissionRequest": "agent_waiting",  # Codex fragt gleich um Erlaubnis
    "Stop": "agent_done",
    "Interrupt": None,                     # du hast selbst mit Esc gestoppt (wie bei Claude)
    "SessionEnd": None,
}
# PreModelRequest, PostModelRequest, PreCompact usw. kommen oft und ändern nichts am Licht: nicht abonniert.

EVENTS = list(MAP)


def to_state(payload: dict) -> tuple[str | None, bool]:
    """Gibt (zustand, bekannt) zurück. bekannt=False -> Event ignorieren."""
    ev = payload.get("hook_event_name", "")
    if ev in MAP:
        return MAP[ev], True
    return None, False
