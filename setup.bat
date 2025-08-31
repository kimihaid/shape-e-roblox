@echo off
REM ShapeForge for Roblox - Windows Startup Script
REM This script sets up and runs the ShapeForge application

echo.
echo ========================================
echo   ShapeForge for Roblox - Setup
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python is not installed or not in PATH
    echo.
    echo Please install Python 3.8+ from:
    echo https://www.python.org/downloads/
    echo.
    echo Make sure to check "Add Python to PATH" during installation
    echo.
    pause
    exit /b 1
)

echo ✅ Python found
python --version

REM Check if pip is available
pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ pip is not available
    echo Please reinstall Python with pip included
    pause
    exit /b 1
)

echo ✅ pip found

REM Install core dependencies
echo.
echo 🔧 Installing core dependencies...
pip install torch torchvision numpy Pillow fastapi uvicorn trimesh pydantic python-multipart aiofiles requests

REM Try to install Shap-E
echo.
echo 🤖 Installing Shap-E...
pip install git+https://github.com/openai/shap-e.git

REM Check if Node.js is installed for frontend
echo.
echo 🔍 Checking Node.js...
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ⚠️  Node.js not found. Frontend will not be available.
    echo To install Node.js: https://nodejs.org/
) else (
    echo ✅ Node.js found
    node --version
    
    REM Install frontend dependencies
    if exist "frontend\package.json" (
        echo.
        echo ⚛️  Installing frontend dependencies...
        cd frontend
        npm install
        cd ..
    )
)

REM Create output directory
if not exist "output" mkdir output
if not exist "static" mkdir static

echo.
echo ========================================
echo   Setup Complete!
echo ========================================
echo.
echo To start ShapeForge:
echo 1. Backend: python src\api_server.py
echo 2. Frontend: cd frontend ^&^& npm run dev
echo.
echo Then open http://localhost:3000 in your browser
echo.
pause