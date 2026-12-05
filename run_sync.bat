@echo off
chcp 65001 >nul
cd /d "%~dp0"
"%~dp0..\PYTHON_PORTABLE\python.exe" sync_to_gsheets.py
pause
