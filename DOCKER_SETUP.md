# Docker Container Setup Guide

This document provides comprehensive instructions for setting up and running the ShapeForge Roblox application using Docker containers.

## 🎯 Overview

The ShapeForge application is containerized using Docker with the following architecture:
- **Backend**: Python FastAPI server with Shap-E AI model and CUDA support
- **Frontend**: React application served with Nginx
- **Cache**: Redis for async job processing
- **Worker**: Celery worker for background 3D generation tasks

## 🔧 Prerequisites

### Required Software
- **Docker Desktop** (Windows/Mac) or **Docker Engine** (Linux)
- **Docker Compose** v3.8+
- **NVIDIA Docker** (optional, for GPU acceleration)

### System Requirements
- **RAM**: Minimum 8GB, Recommended 16GB+
- **Storage**: At least 10GB free space
- **GPU**: NVIDIA GPU with CUDA 11.8+ support (optional)
- **CPU**: Multi-core processor recommended

### Installing Prerequisites

#### Windows
```bash
# Install Docker Desktop from https://docker.com/products/docker-desktop
# Enable WSL2 integration for better performance
# Install NVIDIA Container Toolkit if you have an NVIDIA GPU
```

#### Linux (Ubuntu/Debian)
```bash
# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Install NVIDIA Container Toolkit (for GPU support)
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | sudo tee /etc/apt/sources.list.d/nvidia-docker.list
sudo apt-get update && sudo apt-get install -y nvidia-container-toolkit
sudo systemctl restart docker
```

## 🚀 Quick Start

### 1. Clone and Setup
```bash
git clone <repository-url>
cd shap-e
```

### 2. Configure Environment
```bash
# Copy environment template
cp .env.docker .env

# Edit configuration if needed
# nano .env  # Linux/Mac
# notepad .env  # Windows
```

### 3. Build and Run (Automated)
```bash
# Windows
docker-build.bat && docker-run.bat

# Linux/Mac  
chmod +x docker-build.sh docker-run.sh
./docker-build.sh && ./docker-run.sh
```

### 4. Access Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## 📦 Manual Setup

### Build Images
```bash
# Smart build (auto-detects GPU support)
# Windows
docker-build-smart.bat

# Linux/Mac
chmod +x docker-build-smart.sh
./docker-build-smart.sh

# Manual build - all images
docker-compose build

# Build specific services
docker build -f Dockerfile.backend -t shapeforge-backend .      # GPU version
docker build -f Dockerfile.backend-cpu -t shapeforge-backend .  # CPU version
docker build -f Dockerfile.frontend -t shapeforge-frontend .
```

### Run Services
```bash
# Start all services
docker-compose up -d

# Start specific services
docker-compose up -d backend frontend redis

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## ⚙️ Configuration

### Environment Variables

#### Production Settings (.env.docker)
```env
CUDA_VISIBLE_DEVICES=0
MAX_CONCURRENT_JOBS=2
ENVIRONMENT=production
REDIS_URL=redis://redis:6379
MODEL_CACHE_DIR=/app/cache
OUTPUT_DIR=/app/output
```

#### Development Settings (.env.development)
```env
CUDA_VISIBLE_DEVICES=0
MAX_CONCURRENT_JOBS=1
ENVIRONMENT=development
LOG_LEVEL=DEBUG
HOT_RELOAD=true
```

### Volume Configuration

#### Persistent Data
- `model_output`: Generated 3D models (`./output`)
- `model_cache`: Cached AI models (`./cache`)
- `redis_data`: Redis persistence
- `backend_logs`: Application logs

#### Volume Management
```bash
# Create required directories
mkdir -p output cache logs

# Set permissions (Linux/Mac)
chmod 755 output cache logs

# View volume usage
docker system df
```

## 🔧 Service Configuration

### Backend Service
```yaml
backend:
  build:
    context: .
    dockerfile: Dockerfile.backend
  ports:
    - "8000:8000"
  environment:
    - CUDA_VISIBLE_DEVICES=0
    - MAX_CONCURRENT_JOBS=2
  deploy:
    resources:
      reservations:
        devices:
          - driver: nvidia
            count: 1
            capabilities: [gpu]
```

### Frontend Service
```yaml
frontend:
  build:
    context: .
    dockerfile: Dockerfile.frontend
  ports:
    - "3000:3000"
  environment:
    - VITE_API_BASE_URL=http://localhost:8000
```

## 🖥️ GPU Support

### NVIDIA GPU Setup
```bash
# Test GPU access
docker run --rm --gpus all nvidia/cuda:11.8-base-ubuntu20.04 nvidia-smi

# Run with GPU support
docker-compose --profile gpu up -d
```

### CPU-Only Mode
```bash
# Disable GPU
CUDA_VISIBLE_DEVICES="" docker-compose up -d

# Or edit .env file
echo "CUDA_VISIBLE_DEVICES=" >> .env
```

## 📊 Monitoring and Logs

### Health Checks
```bash
# Check service health
docker-compose ps

# Individual service status
docker inspect shapeforge-backend --format='{{.State.Health.Status}}'
```

### Log Management
```bash
# View all logs
docker-compose logs

# Follow specific service
docker-compose logs -f backend

# Last 100 lines
docker-compose logs --tail=100 frontend
```

### Monitoring Setup (Optional)
```bash
# Start with monitoring
docker-compose --profile monitoring up -d

# Access Prometheus
open http://localhost:9090
```

## 🛠️ Troubleshooting

### Common Issues

#### Port Conflicts
```bash
# Find processes using ports
netstat -tulpn | grep :3000  # Linux
netstat -an | findstr :3000  # Windows

# Use different ports
docker-compose -f docker-compose.yml -f docker-compose.override.yml up
```

#### Memory Issues
```bash
# Check Docker memory usage
docker stats

# Increase Docker memory limit in Docker Desktop settings
# Recommended: 8GB minimum, 12GB+ for optimal performance
```

#### GPU Not Detected
```bash
# Verify NVIDIA driver
nvidia-smi

# Test Docker GPU access
docker run --rm --gpus all nvidia/cuda:11.8-base-ubuntu20.04 nvidia-smi

# Check NVIDIA Container Toolkit
sudo systemctl status nvidia-container-toolkit
```

#### Build Failures
```bash
# Clean Docker cache
docker system prune -a

# Rebuild without cache
docker-compose build --no-cache

# Check available disk space
docker system df
```

### Debug Mode
```bash
# Run with debug output
DEBUG=1 docker-compose up

# Interactive container access
docker exec -it shapeforge-backend bash

# Check container logs
docker logs shapeforge-backend --tail=50
```

## 🔒 Security Considerations

### Production Security
```env
# Change default secrets
SECRET_KEY=your-secure-secret-key-here

# Restrict CORS origins
CORS_ORIGINS=https://yourdomain.com

# Use secure Redis password
REDIS_PASSWORD=your-secure-password
```

### Network Security
```bash
# Create custom network
docker network create shapeforge-network

# Run with custom network
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up
```

## 📈 Performance Optimization

### Resource Limits
```yaml
deploy:
  resources:
    limits:
      memory: 8G
      cpus: '4.0'
    reservations:
      memory: 4G
      cpus: '2.0'
```

### Scaling
```bash
# Scale backend workers
docker-compose up -d --scale worker=3

# Scale with Docker Swarm
docker stack deploy -c docker-compose.yml shapeforge
```

## 🔄 Maintenance

### Updates
```bash
# Pull latest images
docker-compose pull

# Rebuild and restart
docker-compose up -d --build

# Rolling update
docker-compose up -d --no-deps --build backend
```

### Backup
```bash
# Backup volumes
docker run --rm -v shap-e_model_output:/backup-source -v $(pwd)/backups:/backup alpine tar czf /backup/models-$(date +%Y%m%d).tar.gz -C /backup-source .

# Restore volumes
docker run --rm -v shap-e_model_output:/restore-target -v $(pwd)/backups:/backup alpine tar xzf /backup/models-20240101.tar.gz -C /restore-target
```

### Cleanup
```bash
# Remove unused containers and images
docker system prune -a

# Remove specific volumes
docker volume rm shap-e_model_cache

# Complete cleanup
docker-compose down -v --remove-orphans
docker system prune -a --volumes
```

## 📚 Additional Resources

### Docker Commands Reference
```bash
# Essential commands
docker-compose up -d          # Start services
docker-compose down           # Stop services
docker-compose logs -f        # Follow logs
docker-compose ps             # Service status
docker-compose restart        # Restart services

# Development commands
docker-compose exec backend bash    # Access backend shell
docker-compose build --no-cache     # Force rebuild
docker-compose pull                 # Update base images
```

### File Structure
```
shap-e/
├── docker-compose.yml           # Main orchestration
├── Dockerfile.backend           # Backend container
├── Dockerfile.frontend          # Frontend container
├── nginx.conf                   # Nginx configuration
├── .env.docker                  # Production environment
├── .env.development             # Development environment
├── .dockerignore                # Docker ignore rules
├── docker-build.sh/.bat        # Build scripts
├── docker-run.sh/.bat          # Run scripts
├── output/                      # Generated models
├── cache/                       # Model cache
└── logs/                        # Application logs
```

## 🆘 Support

### Getting Help
1. Check the logs: `docker-compose logs -f`
2. Verify system requirements are met
3. Ensure Docker and Docker Compose are updated
4. Check the GitHub issues for known problems
5. Create a new issue with logs and system information

### Useful Commands for Support
```bash
# System information
docker version
docker-compose version
nvidia-smi  # If using GPU

# Container information
docker-compose ps
docker-compose logs --tail=100
docker system df
docker inspect shapeforge-backend
```

This completes the Docker container setup for ShapeForge. The application should now be fully containerized and ready for deployment!