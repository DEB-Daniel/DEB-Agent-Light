#!/usr/bin/env python3
"""Läuft in der Cloud: meldet den Zustand einer Claude-Cloud-Sitzung über ntfy an die Lampe zu Hause.

Verschickt wird nur ein Wort und eine Zufallsnummer, z. B. "wartet 3fa9c1d2".
Texte, Titel, Projekt- und Dateinamen verlassen die Sitzung nicht.

    python3 cloud_hook.py --install       # Hooks eintragen (macht das Setup-Skript der Cloud-Umgebung)
    python3 cloud_hook.py --set wartet    # von Hand melden: arbeitet | wartet | fertig | aus

Der geheime Kanalname steht in der Umgebungsvariable AGENT_LIGHT_NTFY_TOPIC. Fehlt sie, passiert nichts.
Die Datei braucht nur Python und curl, damit sie in der Cloud allein lauffähig ist.
"""
from __future__ import annotations

import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import time
from pathlib import Path

HOME = Path.home() / ".agent-light"
WORDS = ("arbeitet", "wartet", "fertig", "aus")
REFRESH_S = 1200   # lange Arbeit alle 20 min neu melden, sonst läuft sie an der Lampe ab

# Eine Karte im Projekt wartet auf dich, auch wenn die Sitzung danach weiterarbeitet oder endet
CARD, CARD_CLOSED = re.compile(r"^mcp__.+__request_decision$"), re.compile(r"^mcp__.+__close_decision$")
ASKING = {"AskUserQuestion", "ExitPlanMode"}
WAITING_NOTES = {"permission_prompt", "elicitation_dialog", "elicitation_url_dialog", "agent_needs_input"}
EVENTS = {"UserPromptSubmit": "", "PreToolUse": "AskUserQuestion|ExitPlanMode|mcp__.*__(request|close)_decision",
          "PostToolUse": "", "PermissionRequest": "", "Notification": "", "Elicitation": "",
          "ElicitationResult": "", "Stop": "", "StopFailure": "", "SessionEnd": ""}


def from_you(prompt: str) -> bool:
    """In Projekten wecken auch andere Ereignisse die Sitzung. Nur deine Nachricht beantwortet eine offene Karte."""
    if "<wake" in prompt or "<coordinator-relay" in prompt:
        return 'trust="principal"' in prompt
    return True


def step(st: dict, p: dict) -> str | None:
    """Rechnet ein Hook-Ereignis in das nächste Wort um (None = nichts melden). `st` merkt sich offene Karten."""
    ev, tool = p.get("hook_event_name", ""), str(p.get("tool_name", ""))
    cards = st.get("cards", 0)
    if ev == "PermissionRequest" or ev == "Elicitation" or (ev == "PreToolUse" and tool in ASKING):
        return "wartet"
    if ev == "Notification":
        return "wartet" if p.get("notification_type") in WAITING_NOTES else None
    if p.get("agent_id"):          # Unteragenten zählen nur, wenn sie dich brauchen
        return None
    if ev == "PreToolUse":
        if CARD.match(tool):
            st["cards"] = cards + 1
            return "wartet"
        if CARD_CLOSED.match(tool):
            st["cards"] = max(0, cards - 1)
            return "wartet" if st["cards"] else "arbeitet"
        return None
    if ev == "UserPromptSubmit":
        if from_you(str(p.get("prompt", ""))):
            st["cards"] = 0
        return "wartet" if st.get("cards") else "arbeitet"
    if ev in ("PostToolUse", "ElicitationResult"):
        return "wartet" if cards else "arbeitet"
    if ev == "Stop":
        return "wartet" if cards else "fertig"
    if ev == "StopFailure":
        return "wartet"
    if ev == "SessionEnd":
        return "wartet" if cards else "aus"
    return None


def send(word: str, number: str) -> bool:
    topic = os.environ.get("AGENT_LIGHT_NTFY_TOPIC", "").strip()
    server = os.environ.get("AGENT_LIGHT_NTFY_SERVER", "https://ntfy.sh").rstrip("/")
    if not re.fullmatch(r"[-_A-Za-z0-9]{16,64}", topic):
        return False
    r = subprocess.run(["curl", "-sf", "-m", "4", "-o", os.devnull, "-H", "Firebase: no",
                        "--data-binary", f"{word} {number}", f"{server}/{topic}"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return r.returncode == 0


def report(session: str, change, now: float | None = None, sender=send) -> str | None:
    """Zustand laden, weiterrechnen, bei einer Änderung melden, merken."""
    now = time.time() if now is None else now
    HOME.mkdir(parents=True, exist_ok=True)
    path = HOME / (re.sub(r"[^\w-]", "", session)[:64] + ".json")
    try:
        st = json.loads(path.read_text())
    except (OSError, ValueError):
        st = {"nr": secrets.token_hex(4)}   # zufällig, nicht aus der Sitzung ableitbar
    word = change(st)
    sent = None
    if word and (word != st.get("word") or now - st.get("at", 0) > REFRESH_S) and sender(word, st["nr"]):
        st["word"], st["at"], sent = word, now, word
    path.write_text(json.dumps(st))
    return sent


def install(home: Path | None = None) -> None:
    """Hooks ergänzen. Was die Cloud-Umgebung selbst schon eingetragen hat, bleibt stehen."""
    home = home or Path.home()
    target = home / ".agent-light" / "cloud_hook.py"
    target.parent.mkdir(parents=True, exist_ok=True)
    if Path(__file__).resolve() != target.resolve():
        shutil.copyfile(__file__, target)
    path = home / ".claude" / "settings.json"
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    s = json.loads(text) if text.strip() else {}
    hooks = s.setdefault("hooks", {})
    for ev, matcher in EVENTS.items():
        groups = [g for g in hooks.get(ev, []) if "cloud_hook.py" not in json.dumps(g)]
        entry = {"hooks": [{"type": "command", "timeout": 8, "command": f'python3 "{target.as_posix()}" || true'}]}
        hooks[ev] = groups + [{"matcher": matcher, **entry} if matcher else entry]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(s, indent=2) + "\n", encoding="utf-8")
    print(f"Agent Light: {len(EVENTS)} Hooks eingetragen in {path}")


def main(argv: list[str]) -> None:
    if argv[:1] == ["--install"]:
        install()
        return
    if argv[:1] == ["--set"] and len(argv) == 2 and argv[1] in WORDS:
        def by_hand(st):
            st["cards"] = 1 if argv[1] == "wartet" else 0   # bleibt, bis du wieder schreibst
            st.pop("word", None)
            return argv[1]
        ok = report(os.environ.get("CLAUDE_CODE_SESSION_ID") or "hand", by_hand)
        print("gemeldet" if ok else "nicht gemeldet (Kanalname gesetzt? ntfy.sh in den erlaubten Domains?)")
        return
    if argv:
        sys.exit(__doc__)
    try:   # Als Hook: nie etwas ausgeben und nie stören
        payload = json.load(sys.stdin)
        report(str(payload.get("session_id") or "default"), lambda st: step(st, payload))
    except Exception:
        pass


if __name__ == "__main__":
    main(sys.argv[1:])
