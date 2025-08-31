#!/bin/bash
# ShapeForge for Roblox - Linux/Mac Startup Script

echo "========================================"
echo "  ShapeForge for Roblox - Setup"
echo "========================================"
echo

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed"
    echo "Please install Python 3.8+ from your package manager"
    echo "Ubuntu/Debian: sudo apt install python3 python3-pip"
    echo "macOS: brew install python3"
    exit 1
fi

echo "✅ Python found"
python3 --version

# Check if pip is available
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not available"
    echo "Please install pip3"
    exit 1
fi

echo "✅ pip3 found"

# Install core dependencies
echo
echo "🔧 Installing core dependencies..."
pip3 install torch torchvision numpy Pillow fastapi uvicorn trimesh pydantic python-multipart aiofiles requests

# Try to install Shap-E
echo
echo "🤖 Installing Shap-E..."
pip3 install git+https://github.com/openai/shap-e.git

# Check if Node.js is installed
echo
echo "🔍 Checking Node.js..."
if ! command -v node &> /dev/null; then
    echo "⚠️  Node.js not found. Frontend will not be available."
    echo "To install Node.js: https://nodejs.org/"
else
    echo "✅ Node.js found"
    node --version
    
    # Install frontend dependencies
    if [ -f "frontend/package.json" ]; then
        echo
        echo "⚛️  Installing frontend dependencies..."
        cd frontend
        npm install
        cd ..
    fi
fi

# Create directories
mkdir -p output static

echo
echo "========================================"
echo "  Setup Complete!"
echo "========================================"
echo
echo "To start ShapeForge:"
echo "1. Backend: python3 src/api_server.py"
echo "2. Frontend: cd frontend && npm run dev"
echo
echo "Then open http://localhost:3000 in your browser"