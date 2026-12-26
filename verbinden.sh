#!/usr/bin/env sh
# KI-Tools mit Agent Light verbinden (Linux/macOS): findet Claude Code, Codex, Antigravity und Gemini CLI.
# Wieder trennen: ./verbinden.sh --remove
cd "$(dirname "$0")/bridge" || exit 1
if command -v uv >/dev/null 2>&1; then
  exec uv run --no-default-groups python -m agent_light.install_hooks "$@"
fi
if [ ! -x .venv/bin/python ]; then
  echo "Bitte zuerst einmal ./start.sh starten, das richtet alles ein."
  exit 1
fi
exec .venv/bin/python -m agent_light.install_hooks "$@"
