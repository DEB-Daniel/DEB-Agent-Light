"""Wird von Gemini CLI und Codex CLI bei jedem Hook gestartet und meldet das Ereignis an die Bridge.

Nur Standardbibliothek und sehr kurz, weil es bei jedem Werkzeugaufruf läuft.
Es darf Gemini nie aufhalten: Läuft die Bridge nicht, passiert einfach nichts.
Auf stdout muss JSON stehen, darum am Ende "{}" (= keine Entscheidung, weitermachen).
"""
import os
import sys
import urllib.request

# 127.0.0.1 statt localhost: Windows probiert sonst erst IPv6 und wartet bis zu 1 s.
DEFAULT = "http://127.0.0.1:8787/hooks/gemini"


def main() -> None:
    url = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("AGENT_LIGHT_GEMINI_URL", DEFAULT)
    try:
        data = sys.stdin.buffer.read()
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=1).close()
    except Exception:  # noqa: BLE001  Bridge aus, Netz weg: egal, Gemini soll weiterarbeiten
        pass
    sys.stdout.write("{}")


if __name__ == "__main__":
    main()
