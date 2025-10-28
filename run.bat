@echo off
REM Cursor & Windsurf Reset Tool - Windows Batch File
REM This script provides an easy way to run the Python tool on Windows

title Cursor & Windsurf Reset Tool

echo ========================================
echo  Cursor ^& Windsurf Reset Tool
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.7+ from https://python.org
    echo Make sure to check "Add Python to PATH" during installation
    pause
    exit /b 1
)

REM Check if we're in the correct directory
if not exist "main.py" (
    echo ERROR: main.py not found
    echo Please run this batch file from the tool directory
    pause
    exit /b 1
)

REM Check if dependencies are installed
python -c "import click, colorama, psutil" >nul 2>&1
if errorlevel 1 (
    echo Installing required dependencies...
    echo.
    python -m pip install -r requirements.txt
    if errorlevel 1 (
        echo ERROR: Failed to install dependencies
        echo Please run: pip install -r requirements.txt
        pause
        exit /b 1
    )
    echo Dependencies installed successfully!
    echo.
)

REM Check command line arguments
if "%1"=="" (
    REM No arguments - run interactive mode
    echo Starting interactive mode...
    echo.
    python main.py
) else if "%1"=="discover" (
    REM Discover applications
    echo Discovering applications...
    echo.
    python main.py discover
) else if "%1"=="clean" (
    REM Clean specific application
    if "%2"=="" (
        echo ERROR: Please specify application name
        echo Usage: run.bat clean [cursor^|windsurf]
        pause
        exit /b 1
    )
    echo Cleaning %2...
    echo.
    python main.py clean %2
) else if "%1"=="clean-all" (
    REM Clean all applications
    echo Cleaning all applications...
    echo.
    python main.py clean-all
) else if "%1"=="help" (
    REM Show help
    python main.py --help
) else (
    REM Invalid argument
    echo Invalid command: %1
    echo.
    echo Available commands:
    echo   run.bat              - Interactive mode
    echo   run.bat discover     - Discover applications
    echo   run.bat clean cursor - Clean Cursor
    echo   run.bat clean windsurf - Clean Windsurf
    echo   run.bat clean-all    - Clean all applications
    echo   run.bat help         - Show detailed help
    echo.
)

REM Pause if there was an error or if running from double-click
if errorlevel 1 pause
if "%1"=="" pause

exit /b 0