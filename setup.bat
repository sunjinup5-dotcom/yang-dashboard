@echo off
rem Yangju park dashboard - first-time setup. Always opens in its own window, so it works when double-clicked or run by Claude.
start "Yangju dashboard setup" powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup.ps1"
