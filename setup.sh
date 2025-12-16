#!/bin/bash

echo "========================================"
echo "Secure Web Search MCP Server Setup"
echo "========================================"
echo

# Check Python installation
if ! command -v python3 &> /dev/null; then
    if ! command -v python &> /dev/null; then
        echo "[ERROR] Python is not installed"
        echo "Please install Python 3.10 or higher"
        exit 1
    fi
    PYTHON_CMD=python
else
    PYTHON_CMD=python3
fi

echo "[1/5] Creating virtual environment..."
$PYTHON_CMD -m venv venv
if [ $? -ne 0 ]; then
    echo "[ERROR] Failed to create virtual environment"
    exit 1
fi
echo "[OK] Virtual environment created"

echo
echo "[2/5] Activating virtual environment..."
source venv/bin/activate
if [ $? -ne 0 ]; then
    echo "[ERROR] Failed to activate virtual environment"
    exit 1
fi
echo "[OK] Virtual environment activated"

echo
echo "[3/5] Installing dependencies..."
pip install -e .
if [ $? -ne 0 ]; then
    echo "[ERROR] Failed to install dependencies"
    exit 1
fi
echo "[OK] Dependencies installed"

echo
echo "[4/5] Creating .env file from template..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "[OK] .env file created - please edit to customize"
else
    echo "[SKIP] .env already exists"
fi

echo
echo "[5/5] Creating logs directory..."
mkdir -p logs
echo "[OK] Logs directory ready"

echo
echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo
echo "Next steps:"
echo "1. Edit .env to customize approved domains and settings"
echo "2. Run: python test_server.py"
echo "3. Configure Claude Desktop (see QUICKSTART.md)"
echo
echo "To activate the virtual environment in the future:"
echo "  source venv/bin/activate"
echo
