# Cursor & Windsurf Reset Tool - PowerShell Script
# This script provides an easy way to run the Python tool on Windows

param(
    [string]$Command = "",
    [string]$App = ""
)

# Set console title
$Host.UI.RawUI.WindowTitle = "Cursor & Windsurf Reset Tool"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host " Cursor & Windsurf Reset Tool" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if Python is installed
try {
    $pythonVersion = python --version 2>&1
    if ($LASTEXITCODE -ne 0) {
        throw "Python not found"
    }
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ ERROR: Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Python 3.7+ from https://python.org" -ForegroundColor Yellow
    Write-Host "Make sure to check 'Add Python to PATH' during installation" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

# Check if we're in the correct directory
if (-not (Test-Path "main.py")) {
    Write-Host "✗ ERROR: main.py not found" -ForegroundColor Red
    Write-Host "Please run this script from the tool directory" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

# Check if dependencies are installed
try {
    python -c "import click, colorama, psutil" 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Installing required dependencies..." -ForegroundColor Yellow
        Write-Host ""
        python -m pip install -r requirements.txt
        if ($LASTEXITCODE -ne 0) {
            throw "Failed to install dependencies"
        }
        Write-Host "✓ Dependencies installed successfully!" -ForegroundColor Green
        Write-Host ""
    } else {
        Write-Host "✓ Dependencies are installed" -ForegroundColor Green
    }
} catch {
    Write-Host "✗ ERROR: Failed to install dependencies" -ForegroundColor Red
    Write-Host "Please run: pip install -r requirements.txt" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

# Execute based on command
switch ($Command.ToLower()) {
    "" {
        # No arguments - run interactive mode
        Write-Host "Starting interactive mode..." -ForegroundColor Green
        Write-Host ""
        python main.py
    }
    "discover" {
        # Discover applications
        Write-Host "Discovering applications..." -ForegroundColor Green
        Write-Host ""
        python main.py discover
    }
    "clean" {
        # Clean specific application
        if ($App -eq "") {
            Write-Host "✗ ERROR: Please specify application name" -ForegroundColor Red
            Write-Host "Usage: .\run.ps1 clean [cursor|windsurf]" -ForegroundColor Yellow
            Read-Host "Press Enter to exit"
            exit 1
        }
        Write-Host "Cleaning $App..." -ForegroundColor Green
        Write-Host ""
        python main.py clean $App
    }
    "clean-all" {
        # Clean all applications
        Write-Host "Cleaning all applications..." -ForegroundColor Green
        Write-Host ""
        python main.py clean-all
    }
    "help" {
        # Show help
        python main.py --help
    }
    default {
        # Invalid argument
        Write-Host "✗ Invalid command: $Command" -ForegroundColor Red
        Write-Host ""
        Write-Host "Available commands:" -ForegroundColor Yellow
        Write-Host "  .\run.ps1              - Interactive mode" -ForegroundColor White
        Write-Host "  .\run.ps1 discover     - Discover applications" -ForegroundColor White
        Write-Host "  .\run.ps1 clean cursor - Clean Cursor" -ForegroundColor White
        Write-Host "  .\run.ps1 clean windsurf - Clean Windsurf" -ForegroundColor White
        Write-Host "  .\run.ps1 clean-all    - Clean all applications" -ForegroundColor White
        Write-Host "  .\run.ps1 help         - Show detailed help" -ForegroundColor White
        Write-Host ""
    }
}

# Pause if running interactively
if ($Command -eq "" -or $MyInvocation.InvocationName -eq "&") {
    Read-Host "Press Enter to exit"
}