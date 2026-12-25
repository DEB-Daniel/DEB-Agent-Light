@echo off
rem Agent Light starten (Windows): Doppelklick genügt. Richtet beim ersten Mal alles ein.
chcp 65001 >nul
if not exist "%~dp0bridge\requirements.txt" (
  echo Bitte die ZIP-Datei zuerst entpacken: Rechtsklick, Alle extrahieren.
  echo Dann start.bat im entpackten Ordner doppelklicken.
  pause
  exit /b 1
)
cd /d "%~dp0bridge"

rem Mit uv (wie an der Hochschule): richtet Python und Pakete selbst ein, siehe pyproject.toml
where uv >nul 2>nul && (
  uv run --no-default-groups agent-light --open
  pause
  exit /b
)
echo Tipp: Mit uv geht es schneller, siehe https://docs.astral.sh/uv/ - starte ohne uv ...

set "PY="
py -3 -c "import sys; sys.exit(sys.version_info < (3, 11))" >nul 2>nul && set "PY=py -3"
if not defined PY python -c "import sys; sys.exit(sys.version_info < (3, 11))" >nul 2>nul && set "PY=python"
if not defined PY (
  echo Python 3.11 oder neuer fehlt.
  echo Bitte von https://www.python.org/downloads/ installieren und "Add python.exe to PATH" anhaken.
  pause
  exit /b 1
)

set "NEU="
if not exist ".venv\Scripts\pip.exe" (
  echo Erster Start: Python-Umgebung wird eingerichtet, dauert 1 bis 2 Minuten ...
  if exist ".venv" rmdir /s /q ".venv"
  %PY% -m venv .venv || (pause & exit /b 1)
  set "NEU=1"
)
.venv\Scripts\python.exe -m pip install -q --disable-pip-version-check -r requirements.txt
if errorlevel 1 if defined NEU (
  rmdir /s /q ".venv"
  echo Pakete konnten nicht installiert werden. Internet da? Dann nochmal starten.
  pause
  exit /b 1
)
if errorlevel 1 echo Pakete konnten nicht aktualisiert werden, offline? Starte mit dem alten Stand.

echo Zum Beenden dieses Fenster schliessen oder Strg+C druecken.
.venv\Scripts\python.exe -m agent_light --open
pause
