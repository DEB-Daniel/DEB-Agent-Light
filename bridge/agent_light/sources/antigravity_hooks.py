"""Übersetzt Hook-Events der Antigravity CLI (Gemini mit Google-Konto) in Agent-Zustände.

Antigravity ist seit 18.06.2026 der Nachfolger der Gemini CLI für private Google-Konten.
Die Felder heißen anders als bei Claude (conversationId, hookEventName), darum bringt
normalize() sie zuerst in dieselbe Form. Ab dann gelten dieselben Regeln.

Einen Hook für „fragt um Erlaubnis“ gibt es nicht (Stand 26.12.2026). Die Statuszeile
der CLI kennt diesen Moment aber: Dafür schickt gemini_relay.py das Ereignis "StatusLine".
Doku: https://antigravity.google/docs/hooks und https://antigravity.google/docs/cli/statusline
"""
from __future__ import annotations

EVENTS = ["PreInvocation", "PreToolUse", "PostToolUse", "Stop"]
TOOL_EVENTS = {"PreToolUse", "PostToolUse"}          # nur diese beiden haben einen Filter (matcher)
FAILED = ("ERROR", "MAX_")                           # Abbruch: du musst nachsehen


def normalize(p: dict) -> dict:
    """Antigravity-Felder -> Namen wie bei Claude Code."""
    ev, sid = str(p.get("hookEventName") or ""), str(p.get("conversationId") or "")
    root = str(p.get("rootConversationId") or sid)
    sub = sid if sid != root else ""                 # Unteragent: eigene Quelle in derselben Sitzung
    if ev == "PreInvocation" and not sub and p.get("invocationNum") == 0:
        ev = "UserPromptSubmit"
    elif ev == "Stop":
        reason = str(p.get("terminationReason") or "")
        if sub:
            ev = "SubagentStop"
        elif reason == "USER_CANCELED":
            ev = "Interrupt"
        elif reason.startswith(FAILED):
            ev = "StopFailure"
    elif ev == "StatusLine":
        ev = "Notification"
    return {"hook_event_name": ev, "session_id": root, "agent_id": sub,
            "cwd": p.get("cwd") or next(iter(p.get("workspacePaths") or []), ""),
            "tool_name": (p.get("toolCall") or {}).get("name", "")}


MAP: dict[str, str | None] = {
    "UserPromptSubmit": "agent_working",
    "PreInvocation": "agent_working",
    "PreToolUse": "agent_working",
    "PostToolUse": "agent_working",
    "Notification": "agent_waiting",     # die Statuszeile meldet nur eine offene Erlaubnis-Frage
    "Stop": "agent_done",
    "StopFailure": "agent_waiting",
    "Interrupt": None,
    "SubagentStop": None,
}


def to_state(payload: dict) -> tuple[str | None, bool]:
    """Gibt (zustand, bekannt) zurück. Erwartet das Ergebnis von normalize()."""
    ev = payload.get("hook_event_name", "")
    if ev == "PreToolUse" and payload.get("tool_name") == "ask_question":
        return "agent_waiting", True
    return MAP.get(ev), ev in MAP
