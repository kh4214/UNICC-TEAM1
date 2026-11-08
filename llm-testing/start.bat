@echo off
setlocal EnableExtensions

rem Run from this script's folder, even when it was double-clicked.
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo.
    echo Setup has not been completed. Double-click setup.bat first.
    pause
    exit /b 1
)

".venv\Scripts\python.exe" -c "import streamlit" >nul 2>&1
if errorlevel 1 (
    echo.
    echo Streamlit is not installed in this project's virtual environment.
    echo Double-click setup.bat, let it finish, and then try again.
    pause
    exit /b 1
)

echo Starting the local UNICC Testing Agent interface...
echo Leave this window open while you use the app. Press Ctrl+C here when finished.
".venv\Scripts\python.exe" -m streamlit run app\streamlit_app.py --server.headless=false
