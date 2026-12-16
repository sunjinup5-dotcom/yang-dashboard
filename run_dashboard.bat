@echo off
rem Yangju park dashboard - local server (LAN access)
cd /d "%~dp0"
echo This PC:      http://localhost:8080
for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr /c:"IPv4"') do echo Other device:%%a:8080
echo Close this window to stop the server.
python -m http.server 8080 --bind 0.0.0.0
