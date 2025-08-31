@echo off
REM Docker Build Script for ShapeForge (Windows)
REM Builds all Docker images for the application

echo 🐋 Building ShapeForge Docker Images...

REM Check if Docker is running
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Docker is not running. Please start Docker and try again.
    exit /b 1
)

REM Check for NVIDIA Docker support
docker run --rm --gpus all nvidia/cuda:11.8-base-ubuntu20.04 nvidia-smi >nul 2>&1
if %errorlevel% equ 0 (
    echo [SUCCESS] NVIDIA Docker support detected
    set GPU_SUPPORT=true
) else (
    echo [WARNING] NVIDIA Docker support not available. GPU acceleration will be disabled.
    set GPU_SUPPORT=false
)

REM Create necessary directories
echo [INFO] Creating necessary directories...
if not exist "output" mkdir output
if not exist "cache" mkdir cache
if not exist "logs" mkdir logs
if not exist "monitoring" mkdir monitoring
if not exist "scripts" mkdir scripts
if not exist "static" mkdir static

REM Build backend image
echo [INFO] Building backend image...
echo [INFO] Trying GPU-enabled image first...
docker build -f Dockerfile.backend -t shapeforge-backend:latest . --no-cache
if %errorlevel% neq 0 (
    echo [WARNING] GPU build failed. Trying CPU-only version...
    docker build -f Dockerfile.backend-cpu -t shapeforge-backend:latest . --no-cache
    if %errorlevel% neq 0 (
        echo [ERROR] Both GPU and CPU builds failed
        echo [INFO] Trying with debug output...
        docker build -f Dockerfile.backend-cpu -t shapeforge-backend:latest . --no-cache --progress=plain
        if %errorlevel% neq 0 (
            echo [ERROR] Backend build failed completely
            exit /b 1
        )
    )
    echo [SUCCESS] Backend image built successfully (CPU-only)
) else (
    echo [SUCCESS] Backend image built successfully (GPU-enabled)
)

REM Build frontend image
echo [INFO] Building frontend image...
docker build -f Dockerfile.frontend -t shapeforge-frontend:latest .
if %errorlevel% neq 0 (
    echo [ERROR] Failed to build frontend image
    exit /b 1
)
echo [SUCCESS] Frontend image built successfully

REM List built images
echo [INFO] Built images:
docker images | findstr shapeforge

echo [SUCCESS] All Docker images built successfully!
echo [INFO] You can now run the application using:
echo [INFO]   docker-run.bat
echo [INFO] or
echo [INFO]   docker-compose up