"""Übersetzt Gemini-CLI-Hook-Events in Agent-Zustände.

Gemini CLI kennt (Stand Dez. 2026) nur Befehls-Hooks: Es startet ein Programm und
gibt ihm das Ereignis als JSON auf stdin. Dieses Programm ist gemini_relay.py, es
leitet das JSON an POST /hooks/gemini weiter. Die Felder heißen fast wie bei Claude
(hook_event_name, session_id, cwd), nur die Ereignisse heißen anders.
Doku: https://geminicli.com/docs/hooks/reference/
"""
from __future__ import annotations

# Hook-Event -> neuer Zustand (None = Agent aus der Liste entfernen)
MAP: dict[str, str | None] = {
    "SessionStart": "agent_working",
    "BeforeAgent": "agent_working",   # du hast eine Aufgabe abgeschickt
    "BeforeTool": "agent_working",
    "AfterTool": "agent_working",
    "AfterAgent": "agent_done",       # Gemini ist mit der Antwort fertig
    "SessionEnd": None,
}
# BeforeModel, AfterModel usw. kommen sehr oft und ändern nichts am Licht: nicht abonniert.

EVENTS = [*MAP, "Notification"]


def to_state(payload: dict) -> tuple[str | None, bool]:
    """Gibt (zustand, bekannt) zurück. bekannt=False -> Event ignorieren."""
    ev = payload.get("hook_event_name", "")
    if ev == "Notification":
        if payload.get("notification_type") == "ToolPermission":
            return "agent_waiting", True
        return None, False
    if ev in MAP:
        return MAP[ev], True
    return None, False
