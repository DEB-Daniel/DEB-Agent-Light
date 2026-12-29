"""Übersetzt Claude-Code-Hook-Events in Agent-Zustände.

Claude Code schickt bei jedem Hook ein JSON mit u.a. `hook_event_name`,
`session_id` und `cwd`. Wir tragen in den Hook-Einstellungen einen kleinen
curl-Befehl ein, der dieses JSON an POST /hooks/claude schickt (examples/claude-settings.json).
"""
from __future__ import annotations

import os
import time

from ..cloud_hook import is_limit, limit_ends

# Hook-Event -> neuer Zustand (None = Agent aus der Liste entfernen)
MAP: dict[str, str | None] = {
    "UserPromptSubmit": "agent_working",
    "PreToolUse": "agent_working",
    "PostToolUse": "agent_working",
    "PostToolUseFailure": "agent_working",
    "SubagentStart": "agent_working",
    "SubagentStop": None,
    "PermissionDenied": "agent_working",
    "PermissionRequest": "agent_waiting",
    "Elicitation": "agent_waiting",
    "ElicitationResult": "agent_working",
    "Stop": "agent_done",
    "StopFailure": "agent_waiting",   # Abbruch: du musst nachsehen (Ausnahme Nutzungslimit, siehe to_state)
    "Interrupt": None,                # du hast selbst mit Esc gestoppt
    "SessionEnd": None,
}

# Diese Werkzeuge sind selbst eine Frage an dich
ASKING_TOOLS = {"AskUserQuestion", "ExitPlanMode"}

# idle_prompt fehlt absichtlich: kommt ~60 s nach "Stop" und hieße sonst dauerhaft "braucht dich"
WAITING_NOTIFICATIONS = {"permission_prompt", "elicitation_dialog",
                         "elicitation_url_dialog", "agent_needs_input"}


def source_id(payload: dict, tool: str = "claude") -> str:
    """Lernfassung: ein Agent, eine Quelle. Mehrere Fenster überschreiben sich gegenseitig.
    Das zu lösen ist deine Abschlussaufgabe in Notebook 8 (08_dein_projekt.ipynb)."""
    return f"agent:{tool}"


def label(payload: dict) -> str:
    cwd = payload.get("cwd") or ""
    return os.path.basename(cwd.rstrip("/\\")) if cwd else ""


def to_state(payload: dict) -> tuple[str | None, bool]:
    """Gibt (zustand, bekannt) zurück. bekannt=False -> Event ignorieren."""
    ev = payload.get("hook_event_name", "")
    if ev == "Notification":
        ntype = payload.get("notification_type", "")
        msg = str(payload.get("message", "")).lower()
        # Ältere Versionen schicken keinen Typ, dann hilft nur der Text
        if ntype in WAITING_NOTIFICATIONS or (not ntype and "permission" in msg):
            return "agent_waiting", True
        return None, False
    if ev == "PreToolUse" and payload.get("tool_name") in ASKING_TOOLS:
        return "agent_waiting", True
    if ev == "StopFailure" and is_limit(payload):
        return "agent_limit", True
    if ev in MAP:
        return MAP[ev], True
    return None, False


# Danach beginnt nichts Neues mehr: Werkzeug-Meldungen direkt dahinter sind Nachzügler
ENDS = {"Stop", "StopFailure", "Interrupt", "SubagentStop", "SessionEnd"}
TOOL_EVENTS = {"PreToolUse", "PostToolUse", "PostToolUseFailure", "PermissionDenied"}
LATE_S = 1.5


def apply(engine, payload: dict, tool: str, state: str | None, ended: dict[str, float]) -> None:
    """Trägt den Zustand ein. Die Hooks laufen im Hintergrund und können sich überholen,
    darum werden Nachzügler erkannt. `ended` merkt sich, welche Quelle gerade aufgehört hat."""
    ev, now = payload.get("hook_event_name", ""), engine.clock()
    src = source_id(payload, tool)
    session = src.split("/")[0]
    if ev == "SubagentStop" and src == session:
        return   # nur der Unteragent ist fertig, der Hauptagent arbeitet weiter
    family = [s for s in engine.entries if s == session or s.startswith(session + "/")]
    old = engine.entries.get(src)
    for s in [s for s, t in ended.items() if now - t >= LATE_S]:
        del ended[s]

    if ev in TOOL_EVENTS and src in ended:
        return
    # PreToolUse kommt direkt vor PermissionRequest und darf "wartet auf dich" nicht überschreiben
    if ev == "PreToolUse" and old and old.state == "agent_waiting" and now - old.since < LATE_S:
        return
    # Die Meldung zur offenen Frage nennt den Unteragenten nicht: Er wartet schon, das genügt
    if ev == "Notification" and any(engine.entries[s].state == "agent_waiting" for s in family):
        return

    if ev in ENDS:
        ended[src] = now
        if ev in ("SessionEnd", "SubagentStop") and old and old.state == "agent_limit":
            return   # das Limit gilt weiter, auch wenn die Sitzung schließt
    else:
        ended.pop(src, None)
    if ev in ("UserPromptSubmit", "Interrupt", "SessionEnd") and src == session:
        for s in family:   # Reste von Unteragenten aufräumen
            engine.clear(s)
    if ev == "Stop" and tool == "claude":
        engine.limit_over()
    if state is None:
        engine.clear(src)
    elif state == "agent_limit":
        ends = limit_ends(payload)
        engine.limit(src, label(payload) or (old.detail if old else ""), ends - time.time() if ends else None)
    else:
        engine.set(src, state, label(payload) or (old.detail if old else ""))
