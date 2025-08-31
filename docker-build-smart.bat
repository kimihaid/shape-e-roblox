@echo off
REM Smart Docker Build Script for ShapeForge (Windows)
REM Automatically detects GPU support and builds appropriate container

echo 🐋 Smart Building ShapeForge Docker Images...

REM Check if Docker is running
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Docker is not running. Please start Docker and try again.
    exit /b 1
)

REM Test for NVIDIA Docker runtime support
echo [INFO] Testing GPU support...
docker run --rm --gpus all nvidia/cuda:11.7.1-runtime-ubuntu20.04 nvidia-smi >nul 2>&1
if %errorlevel% equ 0 (
    echo [SUCCESS] NVIDIA Docker runtime detected - building GPU-enabled image
    set DOCKERFILE=Dockerfile.backend
    set BUILD_TYPE=GPU-enabled
) else (
    echo [INFO] No NVIDIA Docker runtime - building CPU-only image  
    set DOCKERFILE=Dockerfile.backend-cpu
    set BUILD_TYPE=CPU-only
)

REM Create necessary directories
echo [INFO] Creating necessary directories...
if not exist "output" mkdir output
if not exist "cache" mkdir cache
if not exist "logs" mkdir logs
if not exist "monitoring" mkdir monitoring
if not exist "scripts" mkdir scripts
if not exist "static" mkdir static

REM Build backend image with selected Dockerfile
echo [INFO] Building %BUILD_TYPE% backend image...
docker build -f %DOCKERFILE% -t shapeforge-backend:latest .
if %errorlevel% neq 0 (
    echo [ERROR] Failed to build backend image
    exit /b 1
)
echo [SUCCESS] Backend image built successfully (%BUILD_TYPE%)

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
echo [INFO] Backend type: %BUILD_TYPE%
echo [INFO] You can now run the application using:
echo [INFO]   docker-run.bat
echo [INFO] or
echo [INFO]   docker-compose up