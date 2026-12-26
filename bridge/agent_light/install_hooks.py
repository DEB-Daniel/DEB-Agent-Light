"""KI-Tools mit Agent Light verbinden, ohne JSON von Hand zusammenzuführen.

    python -m agent_light.install_hooks              # alle Tools, die auf diesem PC gefunden werden
    python -m agent_light.install_hooks --claude     # nur Claude Code: ~/.claude/settings.json
    python -m agent_light.install_hooks --codex      # nur Codex (ChatGPT): ~/.codex/hooks.json
    python -m agent_light.install_hooks --antigravity  # nur Antigravity (Gemini): ~/.gemini/config/hooks.json
    python -m agent_light.install_hooks --gemini     # nur die ältere Gemini CLI: ~/.gemini/settings.json
    python -m agent_light.install_hooks --project .  # nur dieses Projekt (ohne weitere Angabe: Claude Code)
    python -m agent_light.install_hooks --remove     # wieder austragen
    python -m agent_light.install_hooks --dry-run    # nur zeigen, nichts schreiben

Vorhandene Einstellungen und fremde Hooks bleiben erhalten. Vor dem Schreiben
wird eine Sicherung (.bak) angelegt. Mehrmals ausführen schadet nicht.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import urllib.request
from pathlib import Path

from .sources import antigravity_hooks, codex_hooks, gemini_hooks
from .sources.claude_hooks import MAP

URL = "http://127.0.0.1:8787/hooks/claude"


def hook(url: str = URL, event: str = "") -> dict:
    """curl im Hintergrund statt HTTP-Hook: Läuft die Bridge nicht, wartet Windows bei jedem
    Verbindungsversuch etwa 2 s. Ein HTTP-Hook würde damit jeden Schritt von Claude ausbremsen
    und eine Fehlermeldung zeigen. So merkt man eine ausgeschaltete Bridge gar nicht."""
    h = {"type": "command", "shell": "bash", "timeout": 3,
         "command": "curl -s --connect-timeout 0.3 -m 2 -H 'Content-Type: application/json' "
                    f"--data-binary @- {url} >/dev/null 2>&1 || true"}
    if event != "SessionEnd":   # beim Beenden würde ein Hintergrund-Hook mit abgebrochen
        h["async"] = True
    return h


# Alle Events, die die Bridge versteht: die Tabelle MAP plus Notification (wird extra ausgewertet)
EVENTS = ["UserPromptSubmit", "PreToolUse", "PostToolUse", "PostToolUseFailure",
          "SubagentStart", "SubagentStop", "PermissionRequest", "PermissionDenied", "Notification",
          "Elicitation", "ElicitationResult", "Stop", "StopFailure", "Interrupt", "SessionEnd"]
assert set(EVENTS) == set(MAP) | {"Notification"}, "EVENTS und MAP passen nicht zusammen"


def events() -> list[str]:
    return EVENTS


def example(url: str = URL) -> dict:
    """Inhalt von examples/claude-settings.json (ein Test hält beides gleich)."""
    return {"hooks": {ev: [{"hooks": [hook(url, ev)]}] for ev in events()}}


def _ours(h: dict, url: str) -> bool:
    """Unser Hook, auch in der alten Form (type "http")."""
    target = h.get("url", "") if h.get("type") == "http" else h.get("command", "")
    own = (url, URL, URL.replace("127.0.0.1", "localhost"))
    return any(re.search(re.escape(u) + r"(?![\w/-])", target) for u in own)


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
    cmd = h.get("command", "")
    return h.get("type") == "command" and "gemini_relay.py" in cmd and "/hooks/codex" not in cmd


# ---------- Codex CLI (OpenAI, ChatGPT-Konto): auch nur Befehls-Hooks, gleiches Relay ----------
def codex_url(url: str = URL) -> str:
    return gemini_url(url).replace("/hooks/gemini", "/hooks/codex")


def plain_python(py: str) -> str:
    """Python-Pfad ohne Leerzeichen, denn Anführungszeichen am Anfang scheitern unter Windows je nach Shell."""
    if " " in py and os.name == "nt":
        import ctypes
        buf = ctypes.create_unicode_buffer(1024)      # kurzer Name, z. B. C:\\Users\\MAXMUS~1\\...
        if ctypes.windll.kernel32.GetShortPathNameW(py, buf, 1024):
            py = buf.value
    return py if " " not in py else "py -3"


def codex_hook(url: str = URL, python: str | None = None) -> dict:
    py = python or sys.executable
    # Für Windows gibt es "commandWindows": Ein Befehl ohne Anführungszeichen am Anfang läuft in
    # cmd, PowerShell und ohne Shell gleich. Steckt ein Leerzeichen im Python-Pfad, nehmen wir den
    # kurzen Pfad oder den Python-Starter "py" (das Relay braucht nur die Standardbibliothek).
    first = plain_python(py)
    args = f'"{RELAY}" "{codex_url(url)}"'
    # timeout in Sekunden; SessionEnd und Interrupt erlauben höchstens 3
    return {"type": "command", "command": f'"{py}" {args}', "commandWindows": f"{first} {args}", "timeout": 3}


def _ours_codex(h: dict, url: str = "") -> bool:
    return h.get("type") == "command" and "/hooks/codex" in h.get("command", "")


# ---------- Antigravity CLI (Gemini mit Google-Konto): eigenes Format, ein Block mit unserem Namen ----------
NAME = "agent-light"


def antigravity_command(url: str = URL, python: str | None = None, windows: bool | None = None) -> str:
    """Antigravity startet Hooks unter Windows mit cmd.exe, sonst mit sh."""
    py = python or sys.executable
    first = plain_python(py) if (os.name == "nt" if windows is None else windows) else f'"{py}"'
    return f'{first} "{RELAY}" "{gemini_url(url).replace("/hooks/gemini", "/hooks/antigravity")}"'


def antigravity_install(settings: dict, url: str = URL) -> tuple[dict, int]:
    hook_ = {"type": "command", "command": antigravity_command(url), "timeout": 3}
    block = {ev: [{"matcher": "*", "hooks": [hook_]}] if ev in antigravity_hooks.TOOL_EVENTS else [hook_]
             for ev in antigravity_hooks.EVENTS}
    if settings.get(NAME) == block:
        return settings, 0
    return {**settings, NAME: block}, len(block)


def antigravity_remove(settings: dict) -> tuple[dict, int]:
    return {k: v for k, v in settings.items() if k != NAME}, len(settings.get(NAME, {}))


def statusline_install(settings: dict, url: str = URL) -> tuple[dict, int]:
    """Nur die Statuszeile weiß, dass eine Erlaubnis-Frage offen ist. Eine eigene bleibt unangetastet."""
    line = {"type": "command", "command": antigravity_command(url) + " --statusline", "stack_with_default": True}
    old = settings.get("statusLine")
    if old == line or (old and not _our_statusline(old)):
        return settings, 0
    return {**settings, "statusLine": line}, 1


def statusline_remove(settings: dict) -> tuple[dict, int]:
    if not _our_statusline(settings.get("statusLine")):
        return settings, 0
    return {k: v for k, v in settings.items() if k != "statusLine"}, 1


def _our_statusline(line) -> bool:
    return isinstance(line, dict) and "gemini_relay.py" in str(line.get("command", ""))


def _kind(gemini: bool, codex: bool):
    """(Events, eigener Hook?, Hook für ein Event) je nach Agent."""
    if codex:
        return codex_hooks.EVENTS, _ours_codex, lambda url, ev: codex_hook(url)
    if gemini:
        return gemini_hooks.EVENTS, _ours_gemini, lambda url, ev: gemini_hook(url)
    return events(), _ours, hook


def install(settings: dict, url: str = URL, gemini: bool = False, codex: bool = False) -> tuple[dict, int]:
    """Trägt fehlende Hooks ein. Gibt (neue Einstellungen, Anzahl neu) zurück."""
    s = json.loads(json.dumps(settings))  # tiefe Kopie
    hooks = s.setdefault("hooks", {})
    evs, ours, make = _kind(gemini, codex)
    want = {ev: make(url, ev) for ev in evs}
    present = {ev: [h for g in groups for h in g.get("hooks", []) if ours(h, url)] for ev, groups in hooks.items()}
    if {ev: hs for ev, hs in present.items() if hs} == {ev: [h] for ev, h in want.items()}:
        return s, 0
    s, _ = remove(s, url, gemini, codex)      # veraltete Einträge ersetzen
    hooks = s.setdefault("hooks", {})
    for ev, h in want.items():
        hooks.setdefault(ev, []).append({"hooks": [h]})
    return s, len(want)


def remove(settings: dict, url: str = URL, gemini: bool = False, codex: bool = False) -> tuple[dict, int]:
    s = json.loads(json.dumps(settings))
    ours = _kind(gemini, codex)[1]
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


def read_settings(path: Path) -> dict:
    """Vorhandene Einstellungen lesen. Ist die Datei nicht lesbar, abbrechen statt überschreiben."""
    if not path.exists():
        return {}
    text = path.read_text(encoding="utf-8-sig")   # Windows-Editoren setzen gern ein BOM davor
    if not text.strip():
        return {}
    try:
        s = json.loads(text)
    except ValueError as e:
        sys.exit(f"{path} ist kein gültiges JSON ({e}). Nichts geändert, bitte die Datei zuerst reparieren.")
    if not isinstance(s, dict) or not isinstance(s.get("hooks") or {}, dict):
        sys.exit(f"{path} ist anders aufgebaut als erwartet. Nichts geändert.")
    if "hooks" in s and not s["hooks"]:
        del s["hooks"]
    return s


# ---------- Welche Tools gibt es, und was kommt nach dem Eintragen? ----------
TOOLS = {   # Schalter: (Name, was danach zu tun ist)
    "claude": ("Claude Code", "Claude Code neu starten."),
    "codex": ("Codex (ChatGPT)", "Codex neu starten, /hooks eingeben und die Agent-Light-Hooks freigeben. "
                                 "Vorher führt Codex sie nicht aus."),
    "antigravity": ("Antigravity (Gemini)", "Antigravity neu starten."),
    "gemini": ("Gemini CLI", "Gemini CLI neu starten."),
}


def found(home: Path | None = None, which=shutil.which) -> list[str]:
    """Installierte Tools: Entweder gibt es den Befehl oder den Ordner mit den Einstellungen."""
    home = home or Path.home()
    codex_home = Path(os.environ.get("CODEX_HOME") or home / ".codex")
    google = home / ".gemini"
    here = {"claude": which("claude") or (home / ".claude").is_dir(),
            "codex": which("codex") or codex_home.is_dir(),
            "antigravity": which("agy") or any(google.glob("antigravity*")),
            "gemini": which("gemini") or (google / "settings.json").exists()}
    return [t for t, yes in here.items() if yes]


def files(tool: str, project: str | None, url: str, off: bool) -> list[tuple[Path, object]]:
    """[(Datei, Änderung)] je Tool. Die Änderung nimmt die Einstellungen und gibt (neu, Anzahl) zurück."""
    base = Path(project) if project else Path.home()
    if tool == "antigravity":
        hooks = base / ".agents" / "hooks.json" if project else base / ".gemini" / "config" / "hooks.json"
        out = [(hooks, antigravity_remove if off else lambda s: antigravity_install(s, url))]
        if not project:    # die Statuszeile gibt es nur einmal für alle Projekte
            out.append((base / ".gemini" / "antigravity-cli" / "settings.json",
                        statusline_remove if off else lambda s: statusline_install(s, url)))
        return out
    if tool == "codex":    # Projekt: Codex lädt .codex/hooks.json nur in vertrauenswürdigen Projekten
        path = (base / ".codex" if project else Path(os.environ.get("CODEX_HOME") or base / ".codex")) / "hooks.json"
    elif tool == "gemini":
        path = base / ".gemini" / "settings.json"
    else:
        path = base / ".claude" / ("settings.local.json" if project else "settings.json")
    change = remove if off else install
    return [(path, lambda s: change(s, url, tool == "gemini", tool == "codex"))]


def write(path: Path, settings: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        shutil.copy2(path, path.with_suffix(path.suffix + ".bak"))
    path.write_text(json.dumps(settings, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def bridge_runs(url: str) -> bool:
    try:
        urllib.request.urlopen(url.split("/hooks/")[0] + "/", timeout=2).close()
        return True
    except OSError:
        return False


def git_bash() -> bool:
    return os.name != "nt" or bool(shutil.which("git") or shutil.which("bash"))


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description="KI-Tools mit Agent Light verbinden. "
                                             "Ohne Angabe: alle, die auf diesem PC gefunden werden.")
    for tool, (name, _) in TOOLS.items():
        ap.add_argument(f"--{tool}", action="store_true", help=f"nur {name}")
    ap.add_argument("--project", metavar="ORDNER", help="nur für dieses Projekt")
    ap.add_argument("--remove", action="store_true", help="Hooks wieder austragen")
    ap.add_argument("--dry-run", action="store_true", help="nichts schreiben, nur zeigen")
    ap.add_argument("--url", default=URL, help=f"Adresse der Bridge (Standard: {URL})")
    a = ap.parse_args(argv)

    tools = [t for t in TOOLS if getattr(a, t)] or (["claude"] if a.project else found())
    if not tools:
        sys.exit("Kein KI-Tool gefunden. Installiere zuerst eins davon und starte es einmal:\n"
                 "  Claude Code, Codex (ChatGPT) oder Antigravity (Gemini)\n"
                 "Wie das geht, steht in docs/ANLEITUNG.md, Abschnitt „Einen Agenten verbinden“.")
    for tool in tools:
        name, next_step = TOOLS[tool]
        changed = False
        for path, change in files(tool, a.project, a.url, a.remove):
            new, n = change(read_settings(path))
            if n and a.dry_run:
                print(json.dumps(new, indent=2, ensure_ascii=False))
                print(f"(Probelauf) {name}: {path} würde geändert.")
            elif n:
                write(path, new)
                changed = True
                print(f"{name}: {'ausgetragen aus' if a.remove else 'eingetragen in'} {path}")
        if not changed and not (a.dry_run and n):
            print(f"{name}: Nichts zu tun, schon {'ausgetragen' if a.remove else 'verbunden'}.")
        if a.remove or a.dry_run:
            continue
        if changed:
            print(f"  Jetzt: {next_step}")
        if tool == "claude" and not git_bash():
            print("  Es fehlt noch Git for Windows: https://git-scm.com/download/win")
        if tool == "antigravity" and not a.project and not _our_statusline(
                read_settings(Path.home() / ".gemini" / "antigravity-cli" / "settings.json").get("statusLine")):
            print("  Du hast eine eigene Statuszeile, sie bleibt. Das Licht zeigt dann keine Erlaubnis-Fragen an.")
    if not a.remove and not a.dry_run:
        print("\nAgent Light läuft. Gib deinem KI-Tool eine Aufgabe, dann leuchtet es lila."
              if bridge_runs(a.url) else "\nAgent Light läuft gerade nicht: start.bat (Mac/Linux: start.sh) starten.")
        if "claude" in tools:
            print("\nBonus: Claude darf dich selbst rufen (MCP), in allen Projekten:")
            print(f'  claude mcp add --scope user agent-light -- "{sys.executable}" -m agent_light.mcp_server')


if __name__ == "__main__":
    main()
