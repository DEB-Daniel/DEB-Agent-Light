"""Hooks für Claude Code eintragen, ohne JSON von Hand zusammenzuführen.

    python -m agent_light.install_hooks              # global: ~/.claude/settings.json
    python -m agent_light.install_hooks --project .  # nur dieses Projekt: .claude/settings.local.json
    python -m agent_light.install_hooks --remove     # wieder austragen
    python -m agent_light.install_hooks --dry-run    # nur zeigen, nichts schreiben
    python -m agent_light.install_hooks --gemini     # für Gemini CLI: ~/.gemini/settings.json

Vorhandene Einstellungen und fremde Hooks bleiben erhalten. Vor dem Schreiben
wird eine Sicherung (.bak) angelegt. Mehrmals ausführen schadet nicht.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

from .sources import gemini_hooks
from .sources.claude_hooks import MAP

URL = "http://localhost:8787/hooks/claude"


def hook(url: str = URL) -> dict:
    return {"type": "http", "url": url, "timeout": 2,
            "headers": {"Authorization": "Bearer $AGENT_LIGHT_TOKEN"},
            "allowedEnvVars": ["AGENT_LIGHT_TOKEN"]}


# Alle Events, die die Bridge versteht: die Tabelle MAP plus Notification (wird extra ausgewertet)
EVENTS = ["SessionStart", "UserPromptSubmit", "PreToolUse", "PostToolUse", "PostToolUseFailure",
          "PostToolBatch", "SubagentStart", "PermissionRequest", "PermissionDenied", "Notification",
          "Elicitation", "ElicitationResult", "Stop", "StopFailure", "SessionEnd"]
assert set(EVENTS) == set(MAP) | {"Notification"}, "EVENTS und MAP passen nicht zusammen"


def events() -> list[str]:
    return EVENTS


def example(url: str = URL) -> dict:
    """Inhalt von examples/claude-settings.json (ein Test hält beides gleich)."""
    return {"hooks": {ev: [{"hooks": [hook(url)]}] for ev in events()}}


def _ours(h: dict, url: str) -> bool:
    return h.get("type") == "http" and h.get("url", "").endswith("/hooks/claude") and (
        h.get("url") == url or "localhost" in h.get("url", "") or "127.0.0.1" in h.get("url", ""))


# ---------- Gemini CLI: nur Befehls-Hooks, darum ein kleines Weiterleit-Skript ----------
RELAY = Path(__file__).with_name("gemini_relay.py")


def gemini_url(url: str = URL) -> str:
    """Bridge-Adresse für das Relay: /hooks/gemini statt /hooks/claude, 127.0.0.1 statt localhost."""
    return url.replace("/hooks/claude", "/hooks/gemini").replace("//localhost", "//127.0.0.1")


def gemini_hook(url: str = URL, python: str | None = None, windows: bool | None = None) -> dict:
    cmd = f'"{python or sys.executable}" "{RELAY}" "{gemini_url(url)}"'
    # Gemini CLI startet Hooks unter Windows über PowerShell: dort braucht ein Pfad in Anführungszeichen ein "&"
    if windows is None:
        windows = os.name == "nt"
    if windows:
        cmd = "& " + cmd
    return {"type": "command", "name": "agent-light", "timeout": 3000, "command": cmd}


def _ours_gemini(h: dict, url: str = "") -> bool:
    return h.get("type") == "command" and "gemini_relay.py" in h.get("command", "")


def install(settings: dict, url: str = URL, gemini: bool = False) -> tuple[dict, int]:
    """Trägt fehlende Hooks ein. Gibt (neue Einstellungen, Anzahl neu) zurück."""
    s = json.loads(json.dumps(settings))  # tiefe Kopie
    hooks = s.setdefault("hooks", {})
    ours, new, evs = ((_ours_gemini, gemini_hook(url), gemini_hooks.EVENTS) if gemini
                      else (_ours, hook(url), events()))
    added = 0
    for ev in evs:
        groups = hooks.setdefault(ev, [])
        if any(ours(h, url) for g in groups for h in g.get("hooks", [])):
            continue
        groups.append({"hooks": [new]})
        added += 1
    return s, added


def remove(settings: dict, url: str = URL, gemini: bool = False) -> tuple[dict, int]:
    s = json.loads(json.dumps(settings))
    ours = _ours_gemini if gemini else _ours
    hooks, removed = s.get("hooks", {}), 0
    for ev in list(hooks):
        for g in hooks[ev]:
            before = len(g.get("hooks", []))
            g["hooks"] = [h for h in g.get("hooks", []) if not ours(h, url)]
            removed += before - len(g["hooks"])
        hooks[ev] = [g for g in hooks[ev] if g.get("hooks")]
        if not hooks[ev]:
            del hooks[ev]
    if "hooks" in s and not s["hooks"]:
        del s["hooks"]
    return s, removed


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description="Agent-Light-Hooks in Claude Code (oder Gemini CLI) eintragen")
    ap.add_argument("--project", metavar="ORDNER", help="nur für dieses Projekt (.claude/settings.local.json)")
    ap.add_argument("--remove", action="store_true", help="Hooks wieder austragen")
    ap.add_argument("--dry-run", action="store_true", help="nichts schreiben, nur zeigen")
    ap.add_argument("--url", default=URL, help=f"Adresse der Bridge (Standard: {URL})")
    ap.add_argument("--gemini", action="store_true", help="für Gemini CLI statt Claude Code")
    a = ap.parse_args(argv)

    if a.gemini:
        path = (Path(a.project) if a.project else Path.home()) / ".gemini" / "settings.json"
    else:
        path = (Path(a.project) / ".claude" / "settings.local.json" if a.project
                else Path.home() / ".claude" / "settings.json")
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    new, n = remove(old, a.url, a.gemini) if a.remove else install(old, a.url, a.gemini)
    verb = "entfernt" if a.remove else "eingetragen"
    if n == 0:
        print(f"Nichts zu tun: {path} ist schon aktuell.")
        return
    if a.dry_run:
        print(json.dumps(new, indent=2, ensure_ascii=False))
        print(f"\n(Probelauf) {n} Hooks würden in {path} {verb}.")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        shutil.copy2(path, path.with_suffix(path.suffix + ".bak"))
    path.write_text(json.dumps(new, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{n} Hooks {verb}: {path}")
    if a.gemini and not a.remove:
        print("Gemini CLI neu starten, dann reagiert das Licht.")
    elif not a.remove:
        print("Claude Code neu starten, dann reagiert das Licht.")
        print("\nBonus: Claude darf dich selbst rufen (MCP), in allen Projekten:")
        print(f'  claude mcp add --scope user agent-light -- "{sys.executable}" -m agent_light.mcp_server')


if __name__ == "__main__":
    main()
