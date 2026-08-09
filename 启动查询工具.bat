@echo off
chcp 65001 >nul
cd /d "%~dp0"
where pythonw >nul 2>nul
if %errorlevel% EQU 0 (
    start "" pythonw "%~dp0permission_query_gui.py"
) else (
    python "%~dp0permission_query_gui.py"
    pause
)
