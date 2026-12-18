@echo off
rem Yangju park dashboard - first-time setup (Tampermonkey, user script, desktop shortcuts, VWorld key)
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup.ps1"
