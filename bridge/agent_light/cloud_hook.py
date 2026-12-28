#!/usr/bin/env python3
"""Läuft in der Cloud: meldet den Zustand einer Claude-Cloud-Sitzung über ntfy an die Lampe zu Hause.

Verschickt wird nur ein Wort und eine Zufallsnummer, z. B. "wartet 3fa9c1d2".
Texte, Titel, Projekt- und Dateinamen verlassen die Sitzung nicht.

    python3 cloud_hook.py --set wartet    # von Hand melden: arbeitet | wartet | fertig | limit | aus

Die Hooks trägt das Plugin ein, das sources/cloud.py packt.
Der geheime Kanalname steht in der Umgebungsvariable AGENT_LIGHT_NTFY_TOPIC. Fehlt sie, passiert nichts.
Die Datei braucht nur Python und curl, damit sie in der Cloud allein lauffähig ist.
"""
from __future__ import annotations

import json
import os
import re
import secrets
import subprocess
import sys
import time
from pathlib import Path

HOME = Path.home() / ".agent-light"
WORDS = ("arbeitet", "wartet", "fertig", "limit", "aus")
REFRESH_S = 1200   # lange Arbeit alle 20 min neu melden, sonst läuft sie an der Lampe ab
# ntfy lehnt ab (429): Das Tageslimit gilt pro IP-Adresse, und die teilen sich viele Cloud-Sitzungen.
# Die Adresse wechselt, darum klappt es oft schon beim nächsten Versuch. So lange warten wir jeweils:
PAUSES = (3, 5, 10, 20, 30, 60, 120, 300, 600, 900)
CALM_S = 30        # „fertig“ erst nach so viel Ruhe: kurze Züge hintereinander kosten sonst je zwei Meldungen
GRACE_S = 20       # so viel Vorsprung hat der Nachholer vor den Hooks

# Eine Karte im Projekt wartet auf dich, auch wenn die Sitzung danach weiterarbeitet oder endet
# (das Werkzeug heißt je nach Version anders)
CARD = re.compile(r"^mcp__.+__(ask|request)_decision$")
CARD_CLOSED = re.compile(r"^mcp__.+__(close|withdraw)_decision$")
ASKING = {"AskUserQuestion", "ExitPlanMode"}
WAITING_NOTES = {"permission_prompt", "elicitation_dialog", "elicitation_url_dialog", "agent_needs_input"}
LIMIT_TEXT = re.compile(r"\bhit your .{0,40}\blimit\b", re.I)   # falls das Feld "error" fehlt
EVENTS = {"UserPromptSubmit": "",
          "PreToolUse": "AskUserQuestion|ExitPlanMode|mcp__.*__(ask|request|close|withdraw)_decision",
          "PostToolUse": "", "PermissionRequest": "", "Notification": "", "Elicitation": "",
          "ElicitationResult": "", "Stop": "", "StopFailure": "", "SessionEnd": ""}


AUTOMATIC = ("<wake", "<coordinator-relay", "<project_claude_message", "<task-notification")
YOURS = re.compile(r'trust="principal"|<cited\b[^>]*\bauthor="user"')   # direkt oder vom Koordinator weitergereicht


def from_you(prompt: str) -> bool:
    """In Projekten wecken auch andere Ereignisse die Sitzung. Nur deine Nachricht beantwortet eine offene Karte."""
    return not any(a in prompt for a in AUTOMATIC) or bool(YOURS.search(prompt))


def is_limit(p: dict) -> bool:
    """Nutzungslimit erreicht? Dann hilft nur warten. Andere Abbrüche (Anmeldung, Guthaben, Server) brauchen dich."""
    error = str(p.get("error") or "unknown")
    text = f"{p.get('error_details') or ''} {p.get('last_assistant_message') or ''}"
    return error == "rate_limit" or (error == "unknown" and bool(LIMIT_TEXT.search(text)))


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
        return "limit" if is_limit(p) and not cards else "wartet"
    if ev == "SessionEnd":
        return "wartet" if cards else "aus"
    return None


def send(word: str, number: str) -> bool | None:
    """True = angekommen, False = später nochmal, None = kein Kanal eingerichtet."""
    topic = os.environ.get("AGENT_LIGHT_NTFY_TOPIC", "").strip()
    server = os.environ.get("AGENT_LIGHT_NTFY_SERVER", "https://ntfy.sh").rstrip("/")
    if not re.fullmatch(r"[-_A-Za-z0-9]{16,64}", topic):
        return None
    r = subprocess.run(["curl", "-sf", "-m", "4", "-o", os.devnull, "-H", "Firebase: no",
                        "--data-binary", f"{word} {number}", f"{server}/{topic}"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return r.returncode == 0


def state_file(session: str) -> Path:
    return HOME / (re.sub(r"[^\w-]", "", session)[:64] + ".json")


def load(session: str) -> dict:
    try:
        return json.loads(state_file(session).read_text())
    except (OSError, ValueError):
        return {"nr": secrets.token_hex(4)}   # zufällig, nicht aus der Sitzung ableitbar


def save(session: str, st: dict) -> None:
    path = state_file(session)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(f".{secrets.token_hex(3)}.tmp")   # nie eine halbe Datei: Hooks laufen parallel
    tmp.write_text(json.dumps(st))
    tmp.replace(path)


def settle(st: dict, word: str, ok: bool | None, now: float) -> None:
    """Merkt sich, ob die Meldung ankam. Wenn nicht, wird die Pause bis zum nächsten Versuch länger."""
    if ok:
        st.update(word=word, at=now)
        st.pop("next", None)
        st.pop("fails", None)
    elif ok is False:
        st["fails"] = st.get("fails", 0) + 1
        st["next"] = now + PAUSES[min(st["fails"], len(PAUSES)) - 1]


def start_retry(session: str, run: str) -> None:
    subprocess.Popen([sys.executable, os.path.abspath(__file__), "--retry", session, run], start_new_session=True,
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def retry(session: str, run: str, sender=send, sleep=time.sleep, clock=time.time) -> None:
    """Holt eine abgelehnte Meldung nach, auch wenn die Sitzung wartet und kein Hook mehr kommt.
    Verschickt wird immer nur der neueste Stand. Nach der letzten Pause ist Schluss."""
    while True:
        st = load(session)
        if st.get("run") != run or "next" not in st:
            return
        if (wait := st["next"] - clock()) > 0:
            sleep(wait)
            continue
        word = st["want"]
        ok = sender(word, st["nr"])
        if ok is None:
            return
        st = load(session)      # während des Sendens kann ein Hook weitergeschrieben haben
        settle(st, word, ok, clock())
        if ok and st.get("want") != word:
            st["next"] = clock()
        save(session, st)
        if not ok and st.get("fails", 0) > len(PAUSES):
            return


def report(session: str, change, now: float | None = None, sender=send, later=start_retry) -> str | None:
    """Zustand laden, weiterrechnen, bei einer Änderung melden, merken."""
    now = time.time() if now is None else now
    st, sent, run = load(session), None, None
    if word := change(st):
        calm = "next" in st and not st.get("fails")   # „fertig“ wartet noch auf Ruhe
        if calm and word == "aus":
            word = "fertig"           # die Sitzung endet gleich, also jetzt melden. An der Lampe erlischt es von selbst
        if word == "wartet" != st.get("want"):   # überholt eine abgelehnte unwichtigere Meldung
            st.pop("next", None)
            st.pop("fails", None)
        st["want"] = word
        if word == st.get("word") and now - st.get("at", 0) <= REFRESH_S:
            st.pop("next", None)      # die Lampe zeigt schon das Richtige
            st.pop("fails", None)
        elif word == "fertig" and "next" not in st:
            st.update(next=now + CALM_S, run=(run := secrets.token_hex(4)))
        elif "next" not in st or calm or now > st["next"] + GRACE_S:
            ok = sender(word, st["nr"])
            settle(st, word, ok, now)
            if ok:
                sent = word
            elif ok is False and st["fails"] <= len(PAUSES):
                st["run"] = run = secrets.token_hex(4)
    save(session, st)
    if run:
        later(session, run)
    return sent


def main(argv: list[str]) -> None:
    if argv[:1] == ["--retry"] and len(argv) == 3:
        retry(argv[1], argv[2])
        return
    if argv[:1] == ["--set"] and len(argv) == 2 and argv[1] in WORDS:
        def by_hand(st):
            st["cards"] = 1 if argv[1] == "wartet" else 0   # bleibt, bis du wieder schreibst
            st.pop("word", None)
            return argv[1]
        ok = report(os.environ.get("CLAUDE_CODE_SESSION_ID") or "hand", by_hand)
        print("gemeldet" if ok else "noch nicht gemeldet, kommt später (Kanalname gesetzt? ntfy.sh erlaubt?)")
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
