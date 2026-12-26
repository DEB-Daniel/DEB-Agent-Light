@echo off
rem Agent Light beenden, auch wenn es ohne Fenster laeuft (Autostart). Noetig zum Flashen per USB.
curl -s -f -m 5 -X POST http://127.0.0.1:8787/shutdown >nul && (echo Agent Light wurde beendet.) || (echo Agent Light laeuft gerade nicht.)
"%SystemRoot%\System32\timeout.exe" /t 3 >nul
