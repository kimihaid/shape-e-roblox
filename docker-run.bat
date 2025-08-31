@echo off
REM Docker Run Script for ShapeForge (Windows)
REM Runs the complete ShapeForge application stack

echo 🚀 Starting ShapeForge Application...

REM Check if Docker is running
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Docker is not running. Please start Docker and try again.
    exit /b 1
)

REM Check if images exist
docker image inspect shapeforge-backend:latest >nul 2>&1
if %errorlevel% neq 0 (
    echo [WARNING] Backend image not found. Building images first...
    call docker-build.bat
    if %errorlevel% neq 0 exit /b 1
)

REM Load environment variables
if exist ".env.docker" (
    echo [INFO] Loading Docker environment configuration...
    for /f "usebackq delims=" %%a in (".env.docker") do (
        echo %%a | findstr /v "^#" >nul && set %%a
    )
) else (
    echo [WARNING] Docker environment file not found. Using defaults.
)

REM Create necessary directories
echo [INFO] Creating necessary directories...
if not exist "output" mkdir output
if not exist "cache" mkdir cache
if not exist "logs" mkdir logs

REM Start services
echo [INFO] Starting services with Docker Compose...

REM Check if GPU support is available
docker run --rm --gpus all nvidia/cuda:11.8-base-ubuntu20.04 nvidia-smi >nul 2>&1
if %errorlevel% equ 0 (
    echo [SUCCESS] GPU support available. Starting with GPU acceleration...
    docker-compose up -d
) else (
    echo [WARNING] No GPU support detected. Starting with CPU-only mode...
    set CUDA_VISIBLE_DEVICES=
    docker-compose up -d
)

REM Wait for services to be healthy
echo [INFO] Waiting for services to be healthy...
timeout /t 10 /nobreak >nul

REM Check service status
echo [INFO] Checking service status...
docker-compose ps

REM Check if any service failed
docker-compose ps | findstr "Exit" >nul
if %errorlevel% equ 0 (
    echo [ERROR] Some services failed to start. Showing logs...
    docker-compose logs --tail=50
    exit /b 1
)

echo [SUCCESS] ShapeForge is now running!
echo [INFO] Services available at:
echo [INFO]   📱 Frontend: http://localhost:3000
echo [INFO]   🔧 Backend API: http://localhost:8000
echo [INFO]   📊 API Docs: http://localhost:8000/docs
echo [INFO]   🗃️  Redis: localhost:6379

echo [INFO] To view logs: docker-compose logs -f
echo [INFO] To stop: docker-compose down

echo [INFO] Following logs (Ctrl+C to exit)...
docker-compose logs -f