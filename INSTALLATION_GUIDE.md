# ShapeForge for Roblox - Installation Guide

## 🚀 Quick Start Guide

### Prerequisites Installation

#### 1. Install Python 3.8+
- **Windows**: Download from [python.org](https://www.python.org/downloads/)
  - ✅ **IMPORTANT**: Check "Add Python to PATH" during installation
  - ✅ **IMPORTANT**: Check "Install pip" during installation
- **Alternative**: Install from Microsoft Store (search "Python")

#### 2. Install Node.js 16+ (for web interface)
- Download from [nodejs.org](https://nodejs.org/)
- This includes npm (Node Package Manager)

### 🎯 Installation Options

## Option 1: Full AI Version (Recommended)

```bash
# 1. Install Python dependencies
pip install torch torchvision numpy Pillow fastapi uvicorn trimesh pydantic python-multipart aiofiles requests

# 2. Install Shap-E (AI model)
pip install git+https://github.com/openai/shap-e.git

# 3. Install frontend dependencies
cd frontend
npm install
cd ..
```

## Option 2: Demo Version (No AI, Geometric Shapes)

```bash
# Install only basic dependencies
pip install numpy trimesh fastapi uvicorn pydantic python-multipart aiofiles

# Install frontend (optional)
cd frontend
npm install
cd ..
```

## Option 3: Backend Only (No Web Interface)

```bash
# Install Python dependencies only
pip install numpy trimesh fastapi uvicorn pydantic

# Run backend-only server
python src/demo_api_server.py
```

### 🏃‍♂️ Running the Application

#### Full Version with Frontend:
```bash
# Terminal 1 - Backend
python src/api_server.py

# Terminal 2 - Frontend  
cd frontend
npm run dev

# Open: http://localhost:3000
```

#### Demo Version:
```bash
# Backend only with built-in web interface
python src/demo_api_server.py

# Open: http://localhost:8000
```

#### Test Demo Generation:
```bash
# Test the core functionality
cd src
python demo_shapeforge.py
```

### 🔧 Troubleshooting

#### Python Not Found
```bash
# Check if Python is in PATH
python --version
# or
python3 --version

# If not found, add to PATH or reinstall Python with PATH option
```

#### Missing Dependencies
```bash
# Install missing packages individually
pip install numpy
pip install trimesh
pip install fastapi
pip install uvicorn
```

#### GPU Support (Optional, for faster AI generation)
```bash
# Install PyTorch with CUDA support
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

#### Node.js Issues
```bash
# Check Node.js installation
node --version
npm --version

# Clear npm cache if needed
npm cache clean --force
```

### 📁 Project Structure
```
shap-e/
├── src/
│   ├── shapeforge_core.py      # Full AI version
│   ├── demo_shapeforge.py      # Demo version (geometric shapes)
│   ├── api_server.py           # Full API server
│   └── demo_api_server.py      # Demo API server
├── frontend/                   # React web interface
├── output/                     # Generated 3D models
├── requirements.txt            # Python dependencies
├── setup.py                   # Automated setup script
├── setup.bat                  # Windows setup script
└── setup.sh                  # Linux/Mac setup script
```

### 🎮 Roblox Integration

#### Import Generated Models to Roblox Studio:
1. Generate and download your 3D model (.obj, .fbx, or .gltf)
2. Open Roblox Studio
3. Go to **Avatar** tab → **3D Importer**
4. Select your downloaded file
5. Click **Import**
6. Your model will appear as a Model object in the workspace

#### Roblox Requirements (Automatically Handled):
- ✅ Maximum 10,000 triangles
- ✅ Watertight mesh (no holes)
- ✅ Proper volume (not flat)
- ✅ Compatible file formats (OBJ, FBX, GLTF)

### 🌟 Usage Examples

#### Text Prompts That Work Well:
- `"a wooden chair with red cushion"`
- `"a blue sports car with spoiler"`
- `"a medieval sword with golden handle"`
- `"a small house with triangular roof"`
- `"a green tree with large trunk"`
- `"a futuristic robot with square head"`

#### Style Modifiers:
- Add "low-poly" for game-ready style
- Add "cartoon" for stylized look
- Add "realistic" for detailed models
- Add size words: "large", "small", "tiny"
- Add colors: "red", "blue", "golden"

### 🔄 API Usage

#### Start Generation:
```bash
curl -X POST "http://localhost:8000/api/generate" \
     -H "Content-Type: application/json" \
     -d '{"prompt": "a wooden chair", "target_format": "obj"}'
```

#### Check Status:
```bash
curl "http://localhost:8000/api/jobs/{job_id}"
```

#### Download Model:
```bash
curl -O "http://localhost:8000/output/model_name.obj"
```

### 🚨 Known Issues

1. **Shap-E Installation Fails**: 
   - Try: `pip install --upgrade pip setuptools wheel`
   - Then: `pip install git+https://github.com/openai/shap-e.git`

2. **CUDA Memory Issues**:
   - Reduce batch size in generation config
   - Use CPU mode: Set `CUDA_VISIBLE_DEVICES=""`

3. **Large Model Files**:
   - Models over 50MB may not import to Roblox
   - Reduce triangle count in settings

4. **Frontend Won't Start**:
   - Check Node.js version: `node --version` (needs 16+)
   - Delete `node_modules` and run `npm install` again

### 📞 Support

- 🐛 **Issues**: Create GitHub issue with error details
- 💬 **Questions**: Check the demo mode first
- 📖 **Documentation**: See README.md for detailed info

### 🎉 Success Checklist

- [ ] Python 3.8+ installed and in PATH
- [ ] pip working: `pip --version`
- [ ] Basic dependencies installed: `pip install numpy trimesh fastapi uvicorn`
- [ ] Demo server starts: `python src/demo_api_server.py`
- [ ] Can access web interface: `http://localhost:8000`
- [ ] Can generate demo models (geometric shapes)
- [ ] Optional: Shap-E installed for AI generation
- [ ] Optional: Frontend working with Node.js

---

**🎮 Ready to create amazing 3D content for Roblox!**