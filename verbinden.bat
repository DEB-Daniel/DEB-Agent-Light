@echo off
rem KI-Tools mit Agent Light verbinden: Doppelklick genuegt. Findet Claude Code, Codex, Antigravity und Gemini CLI.
rem Wieder trennen: verbinden.bat --remove
chcp 65001 >nul
cd /d "%~dp0bridge" 2>nul || (echo Bitte die ZIP-Datei zuerst entpacken. & pause & exit /b 1)
where uv >nul 2>nul && (
  uv run --no-default-groups python -m agent_light.install_hooks %*
  pause
  exit /b
)
if not exist ".venv\Scripts\python.exe" (
  echo Bitte zuerst einmal start.bat doppelklicken, das richtet alles ein.
  pause
  exit /b 1
)
.venv\Scripts\python.exe -m agent_light.install_hooks %*
pause
