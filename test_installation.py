#!/usr/bin/env python3
"""
Simple test script to verify ShapeForge installation and dependencies
"""

import sys
import importlib
from pathlib import Path

def test_import(module_name, friendly_name=None):
    """Test if a module can be imported"""
    if friendly_name is None:
        friendly_name = module_name
    
    try:
        importlib.import_module(module_name)
        print(f"✅ {friendly_name}")
        return True
    except ImportError as e:
        print(f"❌ {friendly_name}: {e}")
        return False

def test_dependencies():
    """Test all required dependencies"""
    print("🔍 Testing dependencies...")
    print("-" * 40)
    
    dependencies = [
        ("torch", "PyTorch"),
        ("torchvision", "TorchVision"),
        ("numpy", "NumPy"),
        ("PIL", "Pillow"),
        ("fastapi", "FastAPI"),
        ("uvicorn", "Uvicorn"),
        ("trimesh", "Trimesh"),
        ("pydantic", "Pydantic"),
    ]
    
    success_count = 0
    for module, name in dependencies:
        if test_import(module, name):
            success_count += 1
    
    print("-" * 40)
    print(f"📊 {success_count}/{len(dependencies)} dependencies available")
    
    return success_count == len(dependencies)

def test_shap_e():
    """Test Shap-E specifically"""
    print("\n🤖 Testing Shap-E...")
    print("-" * 40)
    
    try:
        # Try importing shap-e
        import shap_e
        print("✅ Shap-E base module")
        
        # Test specific components
        shap_e_modules = [
            ("shap_e.diffusion.sample", "Sample module"),
            ("shap_e.models.download", "Model download"),
            ("shap_e.util.notebooks", "Notebook utilities"),
        ]
        
        success_count = 0
        for module, name in shap_e_modules:
            if test_import(module, name):
                success_count += 1
        
        print(f"📊 {success_count}/{len(shap_e_modules)} Shap-E modules available")
        return success_count > 0
        
    except ImportError:
        print("❌ Shap-E not installed")
        print("💡 Install with: pip install shap-e")
        return False

def test_file_structure():
    """Test if required files exist"""
    print("\n📁 Testing file structure...")
    print("-" * 40)
    
    required_files = [
        "src/shapeforge_core.py",
        "src/api_server.py",
        "frontend/package.json",
        "requirements.txt",
        "README.md"
    ]
    
    success_count = 0
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"✅ {file_path}")
            success_count += 1
        else:
            print(f"❌ {file_path}")
    
    print(f"📊 {success_count}/{len(required_files)} files found")
    return success_count == len(required_files)

def test_import_core():
    """Test importing our core module"""
    print("\n🔧 Testing core module...")
    print("-" * 40)
    
    try:
        sys.path.append(str(Path("src").absolute()))
        
        # Test basic import
        import shapeforge_core
        print("✅ Core module imports")
        
        # Test class availability
        classes = ["GenerationConfig", "ShapEGenerator", "RobloxMeshOptimizer", "ShapeForgeApp"]
        for class_name in classes:
            if hasattr(shapeforge_core, class_name):
                print(f"✅ {class_name} class")
            else:
                print(f"❌ {class_name} class")
        
        return True
        
    except Exception as e:
        print(f"❌ Core module import failed: {e}")
        return False

def main():
    """Main test function"""
    print("🧪 ShapeForge Installation Test")
    print("=" * 50)
    
    tests = [
        ("Dependencies", test_dependencies),
        ("File Structure", test_file_structure),
        ("Core Module", test_import_core),
        ("Shap-E", test_shap_e),
    ]
    
    passed_tests = 0
    for test_name, test_func in tests:
        if test_func():
            passed_tests += 1
        print()
    
    print("=" * 50)
    print(f"🏆 Test Results: {passed_tests}/{len(tests)} tests passed")
    
    if passed_tests == len(tests):
        print("🎉 All tests passed! ShapeForge is ready to use.")
        print("\nNext steps:")
        print("1. Start backend: python src/api_server.py")
        print("2. Start frontend: cd frontend && npm run dev")
    else:
        print("⚠️  Some tests failed. Please check the installation.")
        
        if not test_import("shap_e"):
            print("\n💡 To install Shap-E:")
            print("pip install git+https://github.com/openai/shap-e.git")

if __name__ == "__main__":
    main()