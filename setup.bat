@echo off
setlocal EnableExtensions

rem Run from this script's folder, even when it was double-clicked.
cd /d "%~dp0"

set "VENV=.venv"
set "PYTHON="

rem Keep a working project environment.  Do not delete or replace it.
if exist "%VENV%\Scripts\python.exe" (
    "%VENV%\Scripts\python.exe" -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1
    if not errorlevel 1 (
        set "PYTHON=%VENV%\Scripts\python.exe"
        echo Using the existing project virtual environment.
        goto :install
    )
)

rem A partly-created .venv can point to a Python installation that no longer exists.
if exist "%VENV%" (
    echo.
    echo The existing .venv is not usable with Python 3.10 or newer.
    echo It was left unchanged to protect your local setup and research files.
    echo Ask the project owner for help, or rename .venv and run this script again.
    pause
    exit /b 1
)

rem Prefer the Windows Python launcher; fall back to python on PATH.
where py >nul 2>&1
if not errorlevel 1 (
    py -3 -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1
    if not errorlevel 1 set "PYTHON=py -3"
)
if not defined PYTHON (
    where python >nul 2>&1
    if not errorlevel 1 (
        python -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1
        if not errorlevel 1 set "PYTHON=python"
    )
)
if not defined PYTHON (
    echo.
    echo Python 3.10 or newer was not found.
    echo Install it from the official Python website: https://www.python.org/downloads/windows/
    echo During installation, select "Add python.exe to PATH" if that option is offered.
    echo Then close this window, open setup.bat again, and try again.
    pause
    exit /b 1
)

echo Creating a project-local virtual environment...
%PYTHON% -m venv "%VENV%"
if errorlevel 1 goto :failed
set "PYTHON=%VENV%\Scripts\python.exe"

:install
echo Installing the project's required Python packages...
"%PYTHON%" -m pip install --upgrade pip
if errorlevel 1 goto :failed
"%PYTHON%" -m pip install -r requirements.txt
if errorlevel 1 goto :failed

echo.
echo Setup complete. Double-click start.bat to launch the local interface.
pause
exit /b 0

:failed
echo.
echo Setup did not finish. No research outputs or frozen study files were changed.
echo Check your internet connection and Python installation, then run setup.bat again.
pause
exit /b 1
