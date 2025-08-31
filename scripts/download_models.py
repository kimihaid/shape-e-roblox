#!/usr/bin/env python3
"""
Pre-download Shap-E models for Docker container
This script attempts to download models during build time to improve startup performance
"""
import sys
import os

def download_models():
    try:
        print("Attempting to download Shap-E models...")
        
        # Try importing shap_e
        import shap_e.models.download as download
        print("✓ Shap-E import successful")
        
        # Download transmitter model
        print("Downloading transmitter model...")
        download.load_model('transmitter', device='cpu')
        print("✓ Transmitter model downloaded")
        
        # Download text300M model  
        print("Downloading text300M model...")
        download.load_model('text300M', device='cpu')
        print("✓ Text300M model downloaded")
        
        print("✅ All Shap-E models downloaded successfully!")
        return True
        
    except ImportError as e:
        print(f"⚠️ Warning: Could not import shap_e: {e}")
        print("Models will be downloaded on first use")
        return False
        
    except Exception as e:
        print(f"⚠️ Warning: Could not download models: {e}")
        print("Models will be downloaded on first use")
        return False

if __name__ == "__main__":
    success = download_models()
    sys.exit(0)  # Always exit successfully to not fail Docker build