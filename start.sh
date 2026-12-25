#!/usr/bin/env sh
# Agent Light starten (Linux/macOS): richtet beim ersten Mal alles ein, öffnet dann den Simulator.
cd "$(dirname "$0")/bridge" || exit 1
# Mit uv (wie an der Hochschule): richtet Python und Pakete selbst ein, siehe pyproject.toml
if command -v uv >/dev/null 2>&1; then
  exec uv run --no-default-groups agent-light --open
fi
echo "Tipp: Mit uv geht es schneller (https://docs.astral.sh/uv/). Starte ohne uv ..."
PY=$(command -v python3 || command -v python)
if [ -z "$PY" ] || ! "$PY" -c 'import sys; sys.exit(sys.version_info < (3, 11))'; then
  echo "Python 3.11 oder neuer fehlt: https://www.python.org/downloads/"
  exit 1
fi
NEU=0
if [ ! -x .venv/bin/pip ]; then
  echo "Erster Start: Python-Umgebung wird eingerichtet (dauert 1 bis 2 Minuten) ..."
  rm -rf .venv
  if ! "$PY" -m venv .venv; then
    rm -rf .venv
    echo "venv fehlt. Ubuntu/Debian: sudo apt install python3-venv"
    exit 1
  fi
  NEU=1
fi
if ! .venv/bin/python -m pip install -q --disable-pip-version-check -r requirements.txt; then
  if [ "$NEU" = 1 ]; then
    rm -rf .venv
    echo "Pakete konnten nicht installiert werden. Internet da? Dann nochmal starten."
    exit 1
  fi
  echo "Pakete konnten nicht aktualisiert werden (offline?). Starte mit dem alten Stand."
fi
exec .venv/bin/python -m agent_light --open
