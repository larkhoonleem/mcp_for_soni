@echo off
echo ========================================
echo Secure Web Search MCP Server Setup
echo ========================================
echo.

REM Check Python installation
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.10 or higher
    exit /b 1
)

echo [1/5] Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo [ERROR] Failed to create virtual environment
    exit /b 1
)
echo [OK] Virtual environment created

echo.
echo [2/5] Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo [ERROR] Failed to activate virtual environment
    exit /b 1
)
echo [OK] Virtual environment activated

echo.
echo [3/5] Installing dependencies...
pip install -e .
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies
    exit /b 1
)
echo [OK] Dependencies installed

echo.
echo [4/5] Creating .env file from template...
if not exist .env (
    copy .env.example .env
    echo [OK] .env file created - please edit to customize
) else (
    echo [SKIP] .env already exists
)

echo.
echo [5/5] Creating logs directory...
if not exist logs mkdir logs
echo [OK] Logs directory ready

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Edit .env to customize approved domains and settings
echo 2. Run: python test_server.py
echo 3. Configure Claude Desktop (see QUICKSTART.md)
echo.
echo To activate the virtual environment in the future:
echo   venv\Scripts\activate
echo.

pause
