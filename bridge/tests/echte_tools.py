"""Prüft die Hooks mit den echten Programmen: Codex CLI, Antigravity CLI und Gemini CLI.

    python tests/echte_tools.py codex antigravity gemini

Es braucht kein Konto: Ein kleiner Server auf diesem Rechner spielt das Sprachmodell. Er lässt das
Tool zuerst einen Befehl ausführen und antwortet dann „Fertig.“. Alles andere ist echt: das Programm,
unser Installer, die Hook-Befehle und die Bridge. Läuft in GitHub Actions (.github/workflows/ki-tools.yml).
Nicht zu Hause starten: Der Test legt Einstellungen im Benutzerordner an.
"""
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import uvicorn

from agent_light import install_hooks
from agent_light.engine import Engine
from agent_light.server import create_app

WINDOWS = os.name == "nt"
MODEL_PORT = 8799
MODEL_URL = f"http://127.0.0.1:{MODEL_PORT}"
COMMAND = "echo hallo > lampe.txt"       # schreibt eine Datei: dafür fragen die Tools um Erlaubnis
seen: list[tuple[str, str]] = []         # (Quelle, Zustand) in der Reihenfolge, wie die Lampe es sieht
requests: list[str] = []
escalate = False                         # Codex fragt nur, wenn das Modell um mehr Rechte bittet


# ---------- das gespielte Sprachmodell ----------
def shell_tool(tools: list) -> tuple[str, dict]:
    """Findet das Werkzeug für Befehle in der Liste, die das Tool mitschickt, und füllt die Pflichtfelder."""
    for t in tools:
        name = t.get("name") or t.get("function", {}).get("name", "")
        if name in ("exec_command", "shell_command", "shell", "run_shell_command", "run_command"):
            schema = t.get("parameters") or t.get("parametersJsonSchema") or {}
            args = {}
            if escalate and "sandbox_permissions" in schema.get("properties", {}):
                args = {"sandbox_permissions": "require_escalated", "justification": "Darf ich die Datei anlegen?"}
            for key, spec in schema.get("properties", {}).items():
                if key in ("cmd", "command", "CommandLine"):
                    args[key] = ["bash", "-lc", COMMAND] if spec.get("type") == "array" else COMMAND
                elif key in schema.get("required", []) and key not in args:
                    kind = str(spec.get("type", "")).lower()
                    args[key] = {"integer": 1000, "number": 1000, "boolean": False}.get(kind, "Test")
            return name, args
    return "", {}


class Model(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def reply(self, body: bytes, kind="application/json"):
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        requests.append(f"GET {self.path}")
        self.reply(b'{"models": [], "data": []}')

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        text = json.dumps(body)
        if "/responses" in self.path:
            tools, done = body.get("tools", []), "function_call_output" in text
        else:
            tools = [d for t in body.get("tools", []) for d in t.get("functionDeclarations", [])]
            done = any("functionResponse" in p for c in body.get("contents", []) for p in c.get("parts", []))
        name, args = ("", {}) if done else shell_tool(tools)
        requests.append(f"POST {self.path} -> {name or 'Text'} {args or ''} von {[t.get('name') for t in tools][:40]}")
        if "/responses" in self.path:
            self.openai(name, args)
        else:
            self.gemini(name, args)

    def openai(self, name, args):
        item = ({"type": "function_call", "id": "fc_1", "call_id": "call_1", "name": name,
                 "arguments": json.dumps(args), "status": "completed"} if name else
                {"type": "message", "id": "msg_1", "role": "assistant", "status": "completed",
                 "content": [{"type": "output_text", "text": "Fertig.", "annotations": []}]})
        use = {"input_tokens": 1, "output_tokens": 1, "total_tokens": 2,
               "input_tokens_details": {"cached_tokens": 0}, "output_tokens_details": {"reasoning_tokens": 0}}
        events = [{"type": "response.created", "response": {"id": "r1"}},
                  {"type": "response.output_item.added", "output_index": 0, "item": item},
                  {"type": "response.output_item.done", "output_index": 0, "item": item},
                  {"type": "response.completed", "response": {"id": "r1", "output": [item], "usage": use}}]
        self.reply("".join(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in events).encode(),
                   "text/event-stream")

    def gemini(self, name, args):
        if "countTokens" in self.path:
            return self.reply(b'{"totalTokens": 1}')
        part = {"functionCall": {"name": name, "args": args}} if name else {"text": "Fertig."}
        answer = {"candidates": [{"index": 0, "content": {"role": "model", "parts": [part]}, "finishReason": "STOP"}],
                  "usageMetadata": {"promptTokenCount": 1, "candidatesTokenCount": 1, "totalTokenCount": 2}}
        if "stream" in self.path:
            self.reply(f"data: {json.dumps(answer)}\r\n\r\n".encode(), "text/event-stream")
        else:
            self.reply(json.dumps(answer).encode())


# ---------- Bridge ----------
def start_servers() -> None:
    threading.Thread(target=ThreadingHTTPServer(("127.0.0.1", MODEL_PORT), Model).serve_forever, daemon=True).start()
    engine = Engine()
    real_set, real_clear = engine.set, engine.clear

    def note(src, state):
        if not seen or seen[-1] != (src, state):
            seen.append((src, state))

    def set_(src, state, *a, **k):
        note(src, state)
        return real_set(src, state, *a, **k)

    def clear(src, *a, **k):
        note(src, "aus")
        return real_clear(src, *a, **k)
    engine.set, engine.clear = set_, clear
    app = create_app(engine, token="", provider=None, repos=[])
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=8787, log_level="warning"))
    threading.Thread(target=server.run, daemon=True).start()
    while not server.started:
        time.sleep(0.1)


# ---------- die Tools ----------
def setup(tool: str, work: Path) -> dict:
    home, env = Path.home(), dict(os.environ)
    if tool == "codex":
        (home / ".codex").mkdir(exist_ok=True)
        (home / ".codex" / "config.toml").write_text(
            'model = "test"\nmodel_provider = "test"\ncheck_for_update_on_startup = false\n'
            f'[model_providers.test]\nname = "Test"\nbase_url = "{MODEL_URL}/v1"\nwire_api = "responses"\n'
            f"[projects.'{work}']\ntrust_level = \"trusted\"\n", encoding="utf-8")
    elif tool == "gemini":
        env |= {"GEMINI_API_KEY": "test", "GOOGLE_GEMINI_BASE_URL": MODEL_URL, "GEMINI_CLI_TRUST_WORKSPACE": "true"}
        path = home / ".gemini" / "settings.json"
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps({"security": {"auth": {"selectedType": "gemini-api-key"}}}), encoding="utf-8")
    else:
        env |= {"GEMINI_API_KEY": "test", "GOOGLE_GEMINI_BASE_URL": MODEL_URL}
        path = home / ".gemini" / "antigravity-cli" / "settings.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"modelProvider": "gemini", "trustedWorkspaces": [str(work)]}), encoding="utf-8")
    install_hooks.main([])                   # ohne Angabe: Der Installer muss das Tool selbst finden
    return env


HEADLESS = {
    "codex": ["codex", "exec", "--dangerously-bypass-hook-trust", "--skip-git-repo-check",
              "--dangerously-bypass-approvals-and-sandbox", "Los"],
    "gemini": ["gemini", "-m", "gemini-2.5-flash", "--yolo", "-p", "Los"],
    "antigravity": ["agy", "--dangerously-skip-permissions", "-p", "Los"],
}
# Mit Oberfläche: Das Tool hält an und fragt um Erlaubnis
ASKING = {
    "codex": ["codex", "--dangerously-bypass-hook-trust", "-a", "on-request", "-s", "read-only", "Los"],
    "gemini": ["gemini", "-m", "gemini-2.5-flash", "-i", "Los"],
}
# Antigravity fehlt hier mit Absicht: Beim ersten Start mit Oberfläche muss ein Mensch den
# Nutzungsbedingungen und der Datennutzung zustimmen. Das klickt kein Test weg. Die Meldung der
# Statuszeile prüft darum nur tests/test_antigravity.py mit nachgebauten Daten.


def states() -> list[str]:
    out = []
    for _, s in seen:
        if not out or out[-1] != s:
            out.append(s)
    return out


def headless(tool: str, env: dict, work: Path) -> bool:
    seen.clear()
    cmd = HEADLESS[tool]
    try:
        r = subprocess.run(["cmd", "/c", *cmd] if WINDOWS else cmd, cwd=work, env=env, timeout=120,
                           stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace")
        print(r.stdout[-1500:], r.stderr[-2500:], sep="\n--- stderr\n")
    except subprocess.TimeoutExpired as e:
        print("ZEIT UM", e.stdout, e.stderr)
    time.sleep(1)
    s = [x for x in states() if x != "aus"]
    return s[:1] == ["agent_working"] and s[-1:] == ["agent_done"]


def asking(tool: str, env: dict, work: Path) -> bool:
    global escalate
    import pyte
    seen.clear()
    escalate = True

    class Screen(pyte.Screen):
        def select_graphic_rendition(self, *attrs, private=False):     # private Farbbefehle kennt pyte nicht
            if not private:
                super().select_graphic_rendition(*attrs)
    screen = Screen(130, 40)
    stream = pyte.Stream(screen)
    cmd = ASKING[tool]
    if WINDOWS:
        from winpty import PtyProcess
        p = PtyProcess.spawn(["cmd", "/c", *cmd], cwd=str(work), env=env, dimensions=(40, 130))
    else:
        from ptyprocess import PtyProcessUnicode
        p = PtyProcessUnicode.spawn(cmd, cwd=str(work), env={**env, "TERM": "xterm-256color"}, dimensions=(40, 130))

    def read():
        try:
            while True:
                data = p.read(4096)
                if "\x1b[6n" in data:         # „Wo steht der Cursor?“ beantwortet sonst das Terminal
                    p.write("\x1b[1;1R")
                stream.feed(data)
        except (EOFError, OSError):
            pass
    threading.Thread(target=read, daemon=True).start()

    def show(title):
        print(f"--- Bildschirm: {title}")
        print("\n".join(ln.rstrip() for ln in screen.display if ln.strip()))

    end = time.time() + 60
    while time.time() < end and "agent_waiting" not in states():
        time.sleep(0.5)
    time.sleep(1.5)
    show("Frage")
    asked = "agent_waiting" in states()
    if asked:
        p.write("y" if tool == "codex" else "\r")
        end = time.time() + 30
        while time.time() < end and states()[-1] != "agent_done":
            time.sleep(0.5)
        show("nach der Antwort")
    p.terminate(force=True)
    escalate = False
    return asked and states()[-1] in ("agent_done", "aus") and "agent_done" in states()


def main(tools: list[str]) -> None:
    if not os.environ.get("CI"):
        sys.exit("Nur für GitHub Actions gedacht, siehe oben.")
    start_servers()
    result = {}
    for tool in tools:
        for name, check in (("arbeitet und fertig", headless), ("wartet auf Erlaubnis", asking)):
            if check is asking and tool not in ASKING:
                continue
            print(f"\n================ {tool}: {name}", flush=True)
            requests.clear()
            work = Path(tempfile.mkdtemp()).resolve()
            env = setup(tool, work)
            try:
                result[f"{tool}: {name}"] = check(tool, env, work)
            except Exception as e:  # noqa: BLE001  die anderen Tools trotzdem prüfen
                result[f"{tool}: {name}"] = False
                print("FEHLER", repr(e))
            print("Lampe:", *seen, sep="\n  ")
            print("Modell:", *[r[:600] for r in requests[:12]], sep="\n  ", flush=True)
    print("\n================ Ergebnis")
    for name, ok in result.items():
        print("OK    " if ok else "FEHLT ", name)
    sys.stdout.flush()
    os._exit(0 if all(result.values()) else 1)


if __name__ == "__main__":
    main(sys.argv[1:] or ["codex", "antigravity", "gemini"])
