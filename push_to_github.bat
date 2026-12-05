@echo off
chcp 65001 >nul
cd /d "%~dp0"
git add -A
git commit -m "Update X12 %date% %time%"
git push
pause
