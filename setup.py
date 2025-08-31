#!/usr/bin/env python3
"""
Quick setup script for ShapeForge Roblox app
This script handles initial setup and dependency installation
"""

import os
import sys
import subprocess
from pathlib import Path

def run_command(command, cwd=None):
    """Run a shell command and return success status"""
    try:
        print(f"Running: {command}")
        result = subprocess.run(command, shell=True, cwd=cwd, check=True)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error running command: {e}")
        return False

def setup_python_environment():
    """Setup Python virtual environment and install dependencies"""
    print("🐍 Setting up Python environment...")
    
    # Create virtual environment
    if not Path("venv").exists():
        if not run_command("python -m venv venv"):
            return False
    
    # Install Python dependencies
    pip_cmd = "venv\\Scripts\\pip" if os.name == 'nt' else "venv/bin/pip"
    if not run_command(f"{pip_cmd} install -r requirements.txt"):
        return False
    
    print("✅ Python environment setup complete!")
    return True

def setup_frontend():
    """Setup React frontend"""
    print("⚛️ Setting up React frontend...")
    
    frontend_dir = Path("frontend")
    if not frontend_dir.exists():
        print("❌ Frontend directory not found!")
        return False
    
    # Install Node.js dependencies
    if not run_command("npm install", cwd=frontend_dir):
        return False
    
    print("✅ Frontend setup complete!")
    return True

def create_directories():
    """Create necessary directories"""
    print("📁 Creating directories...")
    
    directories = ["output", "static", "logs", "src"]
    for dir_name in directories:
        Path(dir_name).mkdir(exist_ok=True)
    
    print("✅ Directories created!")
    return True

def download_shap_e_models():
    """Download Shap-E models if needed"""
    print("🤖 Checking Shap-E models...")
    
    # This will be handled automatically by shap-e when first run
    print("✅ Models will be downloaded automatically on first use!")
    return True

def main():
    """Main setup function"""
    print("🚀 Setting up ShapeForge for Roblox...")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not Path("requirements.txt").exists():
        print("❌ Please run this script from the project root directory!")
        sys.exit(1)
    
    steps = [
        ("Creating directories", create_directories),
        ("Setting up Python environment", setup_python_environment),
        ("Setting up frontend", setup_frontend),
        ("Checking Shap-E models", download_shap_e_models),
    ]
    
    for step_name, step_func in steps:
        print(f"\n📋 {step_name}...")
        if not step_func():
            print(f"❌ Failed: {step_name}")
            sys.exit(1)
    
    print("\n" + "=" * 50)
    print("🎉 Setup complete!")
    print("\nTo start the application:")
    print("1. Backend: python src/api_server.py")
    print("2. Frontend: cd frontend && npm run dev")
    print("\nThen open http://localhost:3000 in your browser!")

if __name__ == "__main__":
    main()