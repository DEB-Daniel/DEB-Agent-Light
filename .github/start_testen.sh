#!/usr/bin/env bash
# Startet Agent Light so, wie du es tust (start.bat oder start.sh), verbindet Claude Code
# und schickt einen echten Hook: Wird das Licht lila? Danach wieder beenden und trennen.
# Läuft auf Windows (Git Bash), macOS und Linux.
set -eu
cd "$(dirname "$0")/.."
export AGENT_LIGHT_TOKEN=test PYTHONUTF8=1
URL=http://127.0.0.1:8787
HIER=$(mktemp -d); mkdir "$HIER/.claude"   # eigener Heimordner, damit keine echten Einstellungen angefasst werden
WIN=0; case "$(uname -s)" in MINGW*|MSYS*) WIN=1 ;; esac

skript() {   # Name ohne Endung, Argumente
  name=$1; shift
  if [ "$WIN" = 1 ]; then USERPROFILE=$(cygpath -w "$HIER") cmd.exe //c "$name.bat" "$@" </dev/null
  else HOME="$HIER" sh "$name.sh" "$@"; fi
}
zustand() { curl -s -H "Authorization: Bearer test" "$URL/state"; }

if [ "$WIN" = 1 ]; then cmd.exe //c "start.bat" </dev/null >"$HIER/start.log" 2>&1 &
else sh start.sh >"$HIER/start.log" 2>&1 & fi
for i in $(seq 90); do curl -sf "$URL/" >/dev/null && break; sleep 1; done
curl -sf "$URL/" >/dev/null || { cat "$HIER/start.log"; echo "Bridge startet nicht"; exit 1; }
echo "Bridge läuft nach etwa $i s"

skript verbinden --claude
BEFEHL=$(sed -n 's/.*"command": "\(.*\)",*$/\1/p' "$HIER/.claude/settings.json" | head -1)
echo "Hook: $BEFEHL"
echo '{"hook_event_name":"UserPromptSubmit","session_id":"ci","cwd":"/tmp/x"}' | bash -c "$BEFEHL"
sleep 1
zustand | grep -q agent_working || { zustand; cat "$HIER/start.log"; echo "Das Licht reagiert nicht"; exit 1; }
echo "Licht: Agent arbeitet"
skript verbinden --claude --remove
if grep -q 8787 "$HIER/.claude/settings.json"; then echo "Hooks nicht ausgetragen"; exit 1; fi
curl -sf -X POST "$URL/shutdown"; echo; sleep 2
if curl -s -m 3 "$URL/" >/dev/null; then echo "Bridge beendet sich nicht"; exit 1; fi
echo "Alles in Ordnung"
