"""Wird von Codex, Gemini und Antigravity bei jedem Hook gestartet und meldet das Ereignis an die Bridge.

Nur Standardbibliothek und sehr kurz, weil es bei jedem Werkzeugaufruf läuft.
Es darf den Agenten nie aufhalten: Läuft die Bridge nicht, passiert einfach nichts.
Auf stdout muss JSON stehen, darum am Ende "{}" (= keine Entscheidung, weitermachen).

Mit --statusline läuft es als Statuszeile der Antigravity CLI. Die Statuszeile bekommt auch
E-Mail-Adresse und Kontingent: Davon geht nichts weiter, nur die Meldung „Frage offen“.
"""
import json
import os
import sys
import urllib.request

# 127.0.0.1 statt localhost: Windows probiert sonst erst IPv6 und wartet bis zu 1 s.
DEFAULT = "http://127.0.0.1:8787/hooks/gemini"


def send(url: str, data: bytes) -> None:
    try:
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=1).close()
    except Exception:  # noqa: BLE001  Bridge aus, Netz weg: egal, der Agent soll weiterarbeiten
        pass


def statusline(url: str, raw: bytes) -> None:
    try:
        p = json.loads(raw)
        if p.get("tool_confirmation_pending"):
            send(url, json.dumps({"hookEventName": "StatusLine", "conversationId": p.get("conversation_id"),
                                  "cwd": p.get("cwd")}).encode())
    except (ValueError, AttributeError):
        pass
    sys.stdout.write("Agent Light")


def main() -> None:
    args = [a for a in sys.argv[1:] if a != "--statusline"]
    url = args[0] if args else os.environ.get("AGENT_LIGHT_GEMINI_URL", DEFAULT)
    raw = sys.stdin.buffer.read()
    if "--statusline" in sys.argv:
        statusline(url, raw)
        return
    send(url, raw)
    sys.stdout.write("{}")


if __name__ == "__main__":
    main()
