@echo off
chcp 65001 >nul
cd /d "%~dp0"
"%~dp0..\PYTHON_PORTABLE\python.exe" -m streamlit run dashboard.py --server.address 0.0.0.0
pause
