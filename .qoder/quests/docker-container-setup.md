# Docker Container Setup for ShapeForge Roblox App

## Implementation Status

### ✅ Completed Implementation

**Core Infrastructure Files:**
- ✅ `docker-compose.yml` - Complete orchestration with backend, frontend, Redis, Celery worker, and monitoring
- ✅ `nginx.conf` - Production-ready Nginx configuration with API proxy and static serving
- ✅ `monitoring/prometheus.yml` - Prometheus monitoring configuration for all services

**Build Automation:**
- ✅ `docker-build.sh` / `docker-build.bat` - Cross-platform build scripts with GPU detection
- ✅ `docker-build-smart.sh` / `docker-build-smart.bat` - Intelligent build system with fallback to CPU-only
- ✅ `docker-run.sh` / `docker-run.bat` - Automated deployment scripts with health checks
- ✅ `docker-diagnose.sh` - Environment diagnostics and troubleshooting tool

**Documentation:**
- ✅ `DOCKER_SETUP.md` - Comprehensive setup guide with prerequisites and configuration
- ✅ `DOCKER_COMPLETE.md` - Implementation completion status and quick start guide
- ✅ `build-status.md` - Build progress tracking and issue resolution status

**Advanced Features Implemented:**
- ✅ Multi-service architecture (backend, frontend, Redis, Celery worker, monitoring)
- ✅ GPU support with NVIDIA Docker runtime integration
- ✅ Smart build system with CPU fallback for environments without GPU
- ✅ Health checks for all services with proper startup dependencies
- ✅ Resource allocation and limits for production deployment
- ✅ Monitoring integration with Prometheus
- ✅ Cross-platform script support (Windows .bat and Linux/Mac .sh)
- ✅ Automated diagnostics and troubleshooting tools

### ⚠️ Needs Implementation

**Missing Core Files:**
- ❌ `Dockerfile.backend` - Main backend container with CUDA support
- ❌ `Dockerfile.backend-cpu` - CPU-only fallback backend container
- ❌ `Dockerfile.frontend` - Frontend container with Nginx serving
- ❌ `.dockerignore` - Build context optimization
- ❌ `.env.docker` - Production environment configuration
- ❌ `.env.development` - Development environment configuration
- ❌ `docker-compose.override.yml` - Development overrides with hot reload

**Required Setup:**
- ❌ Create output/, cache/, logs/ directories
- ❌ Configure environment variables
- ❌ Set up volume permissions

### 🔧 Current Build Issues (From build-status.md)

**Resolved Issues:**
1. ✅ Dockerfile syntax warnings (FROM/AS casing)
2. ✅ Multi-line Python command formatting
3. ✅ Shap-E installation (switched to GitHub source)
4. ✅ Created CPU-only fallback version

**Outstanding Issues:**
1. ⚠️ CUDA base image version compatibility (11.8 vs 11.7)
2. ⚠️ FBX SDK availability (commented out temporarily)

## Overview

This document outlines the Docker containerization strategy for the ShapeForge Roblox application, a full-stack text-to-3D generation web application. The application consists of a Python FastAPI backend with Shap-E integration and a React frontend with Vite build system.

## Architecture

### Application Stack
- **Backend**: Python 3.8+ with FastAPI, Shap-E, PyTorch, Trimesh
- **Frontend**: React 18 with Vite, Three.js, TailwindCSS
- **Dependencies**: CUDA support for GPU acceleration, Redis for async processing
- **Output**: 3D models in OBJ/FBX/GLTF formats optimized for Roblox

### Container Strategy

```mermaid
graph TB
    subgraph "Docker Environment"
        subgraph "Frontend Container"
            A[React App<br/>Port 3000] --> B[Nginx<br/>Static Serving]
        end
        
        subgraph "Backend Container"
            C[FastAPI Server<br/>Port 8000] --> D[Shap-E Core<br/>3D Generation]
            C --> E[File Storage<br/>Output Models]
        end
        
        subgraph "Cache Container"
            F[Redis<br/>Port 6379<br/>Job Queue]
        end
        
        subgraph "Shared Storage"
            G[Volume: Models<br/>/app/output]
            H[Volume: Cache<br/>/app/cache]
        end
    end
    
    A -.->|API Proxy| C
    C -.->|Job Queue| F
    C -.->|Model Files| G
    D -.->|Model Cache| H
```

## Container Architecture

### Multi-Stage Frontend Container

#### Stage 1: Build Environment
```dockerfile
# Node.js build stage for React application
FROM node:18-alpine as frontend-builder
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm ci --only=production
COPY frontend/ ./
RUN npm run build
```

#### Stage 2: Production Serving
```dockerfile
# Nginx serving stage for optimized delivery
FROM nginx:alpine as frontend-production
COPY --from=frontend-builder /app/frontend/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/nginx.conf
EXPOSE 3000
```

### Backend Container with GPU Support

#### Base Image Strategy
```dockerfile
# CUDA-enabled Python base for AI/ML workloads
FROM nvidia/cuda:11.8-devel-ubuntu20.04
```

#### Python Environment Setup
```dockerfile
# System dependencies for 3D processing
RUN apt-get update && apt-get install -y \
    python3.8 \
    python3-pip \
    ffmpeg \
    libgl1-mesa-glx \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*
```

#### Application Layer
```dockerfile
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY src/ ./src/
EXPOSE 8000
```

### Service Composition with Docker Compose

#### Core Services Definition
```yaml
version: '3.8'
services:
  backend:
    build: 
      context: .
      dockerfile: Dockerfile.backend
    ports:
      - "8000:8000"
    environment:
      - CUDA_VISIBLE_DEVICES=0
      - REDIS_URL=redis://redis:6379
    volumes:
      - model_output:/app/output
      - model_cache:/app/cache
    depends_on:
      - redis
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]

  frontend:
    build:
      context: .
      dockerfile: Dockerfile.frontend
    ports:
      - "3000:3000"
    depends_on:
      - backend

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

volumes:
  model_output:
  model_cache:
  redis_data:
```

## Container Configuration

### Environment Variables Management

#### Backend Environment Configuration
| Variable | Purpose | Default Value |
|----------|---------|---------------|
| `CUDA_VISIBLE_DEVICES` | GPU device selection | `0` |
| `MAX_CONCURRENT_JOBS` | Concurrent generation limit | `2` |
| `REDIS_URL` | Redis connection string | `redis://redis:6379` |
| `MODEL_CACHE_DIR` | Shap-E model cache location | `/app/cache` |
| `OUTPUT_DIR` | Generated model output path | `/app/output` |
| `PYTHONPATH` | Python module path | `/app` |

#### Frontend Environment Configuration
| Variable | Purpose | Default Value |
|----------|---------|---------------|
| `VITE_API_BASE_URL` | Backend API endpoint | `http://backend:8000` |
| `VITE_UPLOAD_MAX_SIZE` | File upload size limit | `50MB` |

### Volume Management Strategy

#### Persistent Data Volumes
```yaml
volumes:
  # Generated 3D models storage
  model_output:
    driver: local
    driver_opts:
      type: none
      o: bind
      device: ./output
  
  # Shap-E model cache (Large AI models)
  model_cache:
    driver: local
    driver_opts:
      type: none
      o: bind
      device: ./cache
  
  # Redis job queue persistence
  redis_data:
    driver: local
```

#### Temporary Processing Volumes
```yaml
# In-memory processing for faster I/O
tmpfs:
  - /tmp:size=2G,noexec,nosuid,nodev
```

### Network Configuration

#### Internal Service Communication
```yaml
networks:
  shapeforge_network:
    driver: bridge
    ipam:
      config:
        - subnet: 172.20.0.0/16
```

#### Service Network Assignment
```yaml
services:
  backend:
    networks:
      shapeforge_network:
        ipv4_address: 172.20.0.10
  
  frontend:
    networks:
      shapeforge_network:
        ipv4_address: 172.20.0.20
  
  redis:
    networks:
      shapeforge_network:
        ipv4_address: 172.20.0.30
```

## Build Optimization

### Docker Image Optimization Strategies

#### Multi-Stage Build Benefits
- **Size Reduction**: Separate build and runtime environments
- **Security**: Minimal attack surface in production images
- **Performance**: Optimized layer caching and dependency installation

#### Layer Caching Strategy
```dockerfile
# Copy dependency files first for better caching
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code last (changes frequently)
COPY src/ ./src/
```

#### Build Arguments for Flexibility
```dockerfile
ARG CUDA_VERSION=11.8
ARG PYTHON_VERSION=3.8
ARG NODE_VERSION=18

FROM nvidia/cuda:${CUDA_VERSION}-devel-ubuntu20.04
```

### Image Size Optimization

#### Python Dependencies Optimization
```dockerfile
# Use --no-cache-dir to reduce image size
RUN pip install --no-cache-dir -r requirements.txt

# Clean up package manager cache
RUN apt-get clean && rm -rf /var/lib/apt/lists/*
```

#### Node.js Dependencies Optimization
```dockerfile
# Use npm ci for faster, reliable builds
RUN npm ci --only=production

# Remove development dependencies
RUN npm prune --production
```

## GPU Resource Management

### NVIDIA Container Runtime Configuration

#### GPU Device Allocation
```yaml
deploy:
  resources:
    reservations:
      devices:
        - driver: nvidia
          count: 1
          capabilities: [gpu]
    limits:
      memory: 8G
      cpus: '4.0'
```

#### CUDA Environment Setup
```dockerfile
ENV NVIDIA_VISIBLE_DEVICES=all
ENV NVIDIA_DRIVER_CAPABILITIES=compute,utility
ENV CUDA_CACHE_PATH=/app/cache/cuda
```

### Memory Management Strategy

#### PyTorch Memory Configuration
```python
# Environment variables for PyTorch optimization
ENV PYTORCH_CUDA_ALLOC_CONF=max_split_size_mb:128
ENV CUDA_LAUNCH_BLOCKING=1
```

#### Container Memory Limits
```yaml
services:
  backend:
    mem_limit: 8g
    memswap_limit: 8g
    shm_size: 2g
```

## Security Configuration

### Container Security Best Practices

#### Non-Root User Setup
```dockerfile
# Create application user
RUN groupadd -r shapeforge && useradd -r -g shapeforge shapeforge
USER shapeforge
```

#### File System Permissions
```dockerfile
# Set proper ownership for application directories
RUN chown -R shapeforge:shapeforge /app
RUN chmod 755 /app/output /app/cache
```

#### Network Security
```yaml
# Restrict external access to internal services
services:
  redis:
    ports: []  # No external ports
    expose:
      - "6379"  # Internal only
```

### Secret Management

#### Environment-Based Secrets
```yaml
services:
  backend:
    environment:
      - OPENAI_API_KEY_FILE=/run/secrets/openai_api_key
    secrets:
      - openai_api_key

secrets:
  openai_api_key:
    file: ./secrets/openai_api_key.txt
```

## Health Checks and Monitoring

### Application Health Monitoring

#### Backend Health Check
```dockerfile
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1
```

#### Frontend Health Check
```dockerfile
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
  CMD curl -f http://localhost:3000 || exit 1
```

#### Redis Health Check
```yaml
redis:
  healthcheck:
    test: ["CMD", "redis-cli", "ping"]
    interval: 10s
    timeout: 3s
    retries: 3
```

### Resource Monitoring Strategy

#### Container Resource Limits
```yaml
services:
  backend:
    deploy:
      resources:
        limits:
          cpus: '4.0'
          memory: 8G
        reservations:
          cpus: '2.0'
          memory: 4G
```

#### Logging Configuration
```yaml
services:
  backend:
    logging:
      driver: "json-file"
      options:
        max-size: "100m"
        max-file: "3"
```

## Deployment Strategies

### Development Environment

#### Hot Reload Configuration
```yaml
services:
  backend:
    volumes:
      - ./src:/app/src
    environment:
      - RELOAD=true
    command: uvicorn src.api_server:app --host 0.0.0.0 --port 8000 --reload

  frontend:
    volumes:
      - ./frontend/src:/app/src
    command: npm run dev -- --host 0.0.0.0
```

### Production Environment

#### Optimized Production Configuration
```yaml
services:
  backend:
    restart: unless-stopped
    environment:
      - ENVIRONMENT=production
      - WORKERS=4
    command: gunicorn src.api_server:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000

  frontend:
    restart: unless-stopped
    read_only: true
    tmpfs:
      - /tmp
      - /var/cache/nginx
```

### Scaling Configuration

#### Horizontal Scaling Setup
```yaml
services:
  backend:
    deploy:
      replicas: 3
      update_config:
        parallelism: 1
        delay: 10s
      restart_policy:
        condition: on-failure
        delay: 5s
        max_attempts: 3
```

#### Load Balancer Integration
```yaml
services:
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf
      - ./nginx/ssl:/etc/nginx/ssl
    depends_on:
      - backend
```

## Testing Strategy

### Container Testing Framework

#### Unit Testing in Containers
```dockerfile
# Test stage in multi-stage build
FROM python:3.8 as test
WORKDIR /app
COPY requirements.txt requirements-test.txt ./
RUN pip install -r requirements-test.txt
COPY src/ ./src/
COPY tests/ ./tests/
RUN pytest tests/ -v
```

#### Integration Testing Setup
```yaml
# docker-compose.test.yml
version: '3.8'
services:
  test-backend:
    build:
      context: .
      target: test
    environment:
      - ENVIRONMENT=test
      - REDIS_URL=redis://test-redis:6379
    depends_on:
      - test-redis

  test-redis:
    image: redis:7-alpine
```

### Performance Testing

#### Load Testing Configuration
```yaml
services:
  loadtest:
    image: grafana/k6:latest
    volumes:
      - ./tests/load:/scripts
    command: run /scripts/api-load-test.js
    depends_on:
      - backend
```

## Maintenance and Operations

### Backup and Recovery Strategy

#### Data Backup Configuration
```yaml
services:
  backup:
    image: alpine:latest
    volumes:
      - model_output:/backup/models:ro
      - model_cache:/backup/cache:ro
      - ./backups:/backup/destination
    command: |
      sh -c "
        tar -czf /backup/destination/models-$(date +%Y%m%d-%H%M%S).tar.gz -C /backup models &&
        find /backup/destination -name 'models-*.tar.gz' -mtime +7 -delete
      "
```

#### Automated Cleanup Jobs
```yaml
services:
  cleanup:
    image: alpine:latest
    volumes:
      - model_output:/app/output
    command: |
      sh -c "
        find /app/output -name '*.obj' -mtime +30 -delete &&
        find /app/output -name '*.fbx' -mtime +30 -delete &&
        find /app/output -name '*.gltf' -mtime +30 -delete
      "
```

### Log Management

#### Centralized Logging Setup
```yaml
services:
  backend:
    logging:
      driver: "fluentd"
      options:
        fluentd-address: fluentd:24224
        tag: shapeforge.backend

  fluentd:
    image: fluent/fluentd:v1.12
    volumes:
      - ./fluentd/conf:/fluentd/etc
      - ./logs:/fluentd/log
```

### Configuration Management

#### Environment-Specific Configurations
```bash
# .env.development
CUDA_VISIBLE_DEVICES=0
MAX_CONCURRENT_JOBS=1
LOG_LEVEL=DEBUG

# .env.production  
CUDA_VISIBLE_DEVICES=0,1
MAX_CONCURRENT_JOBS=4
LOG_LEVEL=INFO
```

#### Configuration Validation
```yaml
services:
  config-validator:
    image: alpine:latest
    volumes:
      - ./.env:/config/.env:ro
    command: |
      sh -c "
        if [ ! -f /config/.env ]; then
          echo 'Error: .env file not found'
          exit 1
        fi
        echo 'Configuration validated successfully'
      "
```

## Implementation Files

### Dockerfile.backend
```dockerfile
# Multi-stage build for ShapeForge backend
FROM nvidia/cuda:11.8-devel-ubuntu20.04 as base

# Prevent interactive installation prompts
ENV DEBIAN_FRONTEND=noninteractive

# Install system dependencies
RUN apt-get update && apt-get install -y \
    python3.8 \
    python3-pip \
    python3.8-dev \
    build-essential \
    ffmpeg \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Set Python 3.8 as default
RUN update-alternatives --install /usr/bin/python python /usr/bin/python3.8 1
RUN update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.8 1

# Upgrade pip
RUN python -m pip install --upgrade pip setuptools wheel

# Set working directory
WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Install Shap-E (optional, falls back to demo mode if fails)
RUN pip install git+https://github.com/openai/shap-e.git || echo "Shap-E installation failed, will use demo mode"

# Create non-root user
RUN groupadd -r shapeforge && useradd -r -g shapeforge shapeforge

# Create necessary directories
RUN mkdir -p /app/src /app/output /app/cache /app/static /app/logs
RUN chown -R shapeforge:shapeforge /app

# Copy application code
COPY src/ ./src/

# Set proper permissions
RUN chmod +x ./src/*.py
RUN chown -R shapeforge:shapeforge /app

# Switch to non-root user
USER shapeforge

# Environment variables
ENV PYTHONPATH=/app
ENV CUDA_VISIBLE_DEVICES=0
ENV MAX_CONCURRENT_JOBS=2
ENV OUTPUT_DIR=/app/output
ENV CACHE_DIR=/app/cache

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Expose port
EXPOSE 8000

# Default command (will auto-detect demo vs full mode)
CMD ["python", "src/demo_api_server.py"]
```

### Dockerfile.frontend
```dockerfile
# Multi-stage build for React frontend
FROM node:18-alpine as builder

WORKDIR /app

# Copy package files
COPY frontend/package*.json ./

# Install dependencies
RUN npm ci --only=production

# Copy source code
COPY frontend/ .

# Build application
RUN npm run build

# Production stage with Nginx
FROM nginx:alpine as production

# Copy built files from builder stage
COPY --from=builder /app/dist /usr/share/nginx/html

# Copy custom Nginx configuration
COPY nginx.conf /etc/nginx/nginx.conf

# Create non-root user
RUN addgroup -g 1001 -S nginx-user && \
    adduser -S -D -H -u 1001 -h /var/cache/nginx -s /sbin/nologin -G nginx-user -g nginx-user nginx-user

# Set proper permissions
RUN chown -R nginx-user:nginx-user /var/cache/nginx && \
    chown -R nginx-user:nginx-user /var/log/nginx && \
    chown -R nginx-user:nginx-user /etc/nginx/conf.d

# Touch log files and set permissions
RUN touch /var/log/nginx/access.log /var/log/nginx/error.log && \
    chown nginx-user:nginx-user /var/log/nginx/access.log /var/log/nginx/error.log

# Switch to non-root user
USER nginx-user

# Health check
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD curl -f http://localhost:3000 || exit 1

# Expose port
EXPOSE 3000

# Start Nginx
CMD ["nginx", "-g", "daemon off;"]
```

### nginx.conf
```nginx
events {
    worker_connections 1024;
}

http {
    include       /etc/nginx/mime.types;
    default_type  application/octet-stream;
    
    # Logging
    log_format main '$remote_addr - $remote_user [$time_local] "$request" '
                    '$status $body_bytes_sent "$http_referer" '
                    '"$http_user_agent" "$http_x_forwarded_for"';
    
    access_log /var/log/nginx/access.log main;
    error_log /var/log/nginx/error.log warn;
    
    # Performance settings
    sendfile on;
    tcp_nopush on;
    tcp_nodelay on;
    keepalive_timeout 65;
    types_hash_max_size 2048;
    client_max_body_size 50M;
    
    # Gzip compression
    gzip on;
    gzip_vary on;
    gzip_min_length 10240;
    gzip_proxied expired no-cache no-store private must-revalidate auth;
    gzip_types
        text/plain
        text/css
        text/xml
        text/javascript
        application/javascript
        application/xml+rss
        application/json;
    
    server {
        listen 3000;
        server_name localhost;
        root /usr/share/nginx/html;
        index index.html;
        
        # Handle React Router (SPA)
        location / {
            try_files $uri $uri/ /index.html;
        }
        
        # API proxy to backend
        location /api {
            proxy_pass http://backend:8000;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            
            # WebSocket support
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection "upgrade";
            
            # Increase timeout for long-running generation tasks
            proxy_connect_timeout 300s;
            proxy_send_timeout 300s;
            proxy_read_timeout 300s;
        }
        
        # Serve generated models
        location /output {
            proxy_pass http://backend:8000;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
        
        # Static assets caching
        location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
            expires 1y;
            add_header Cache-Control "public, immutable";
        }
        
        # Security headers
        add_header X-Frame-Options "SAMEORIGIN" always;
        add_header X-Content-Type-Options "nosniff" always;
        add_header X-XSS-Protection "1; mode=block" always;
        add_header Referrer-Policy "no-referrer-when-downgrade" always;
    }
}
```

### docker-compose.yml
```yaml
version: '3.8'

services:
  backend:
    build:
      context: .
      dockerfile: Dockerfile.backend
    container_name: shapeforge-backend
    ports:
      - "8000:8000"
    environment:
      - CUDA_VISIBLE_DEVICES=0
      - MAX_CONCURRENT_JOBS=2
      - REDIS_URL=redis://redis:6379
      - OUTPUT_DIR=/app/output
      - CACHE_DIR=/app/cache
      - PYTHONPATH=/app
    volumes:
      - model_output:/app/output
      - model_cache:/app/cache
      - ./logs:/app/logs
    depends_on:
      redis:
        condition: service_healthy
    networks:
      - shapeforge_network
    restart: unless-stopped
    deploy:
      resources:
        limits:
          memory: 8G
          cpus: '4.0'
        reservations:
          memory: 4G
          cpus: '2.0'
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 60s

  frontend:
    build:
      context: .
      dockerfile: Dockerfile.frontend
    container_name: shapeforge-frontend
    ports:
      - "3000:3000"
    depends_on:
      backend:
        condition: service_healthy
    networks:
      - shapeforge_network
    restart: unless-stopped
    deploy:
      resources:
        limits:
          memory: 512M
          cpus: '1.0'
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:3000"]
      interval: 30s
      timeout: 5s
      retries: 3
      start_period: 30s

  redis:
    image: redis:7-alpine
    container_name: shapeforge-redis
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    networks:
      - shapeforge_network
    restart: unless-stopped
    command: redis-server --appendonly yes
    deploy:
      resources:
        limits:
          memory: 256M
          cpus: '0.5'
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 3s
      retries: 3

volumes:
  model_output:
    driver: local
    driver_opts:
      type: none
      o: bind
      device: ./output
  model_cache:
    driver: local
    driver_opts:
      type: none
      o: bind
      device: ./cache
  redis_data:
    driver: local

networks:
  shapeforge_network:
    driver: bridge
    ipam:
      config:
        - subnet: 172.20.0.0/16
```

### docker-compose.dev.yml
```yaml
# Development override for hot reloading
version: '3.8'

services:
  backend:
    volumes:
      - ./src:/app/src
    environment:
      - RELOAD=true
      - LOG_LEVEL=DEBUG
    command: >
      sh -c "pip install watchdog &&
             python -m uvicorn src.demo_api_server:app 
             --host 0.0.0.0 --port 8000 --reload"

  frontend:
    build:
      target: builder
    volumes:
      - ./frontend/src:/app/src
      - ./frontend/public:/app/public
    command: npm run dev -- --host 0.0.0.0 --port 3000
    environment:
      - VITE_API_BASE_URL=http://localhost:8000
```

### .dockerignore
```gitignore
# Git
.git
.gitignore

# Documentation
*.md
README*
LICENSE

# Node modules
node_modules
npm-debug.log*
yarn-debug.log*
yarn-error.log*

# Python cache
__pycache__
*.pyc
*.pyo
*.pyd
.Python
build
develop-eggs
dist
downloads
eggs
.eggs
lib
lib64
parts
sdist
var
wheels
*.egg-info
.installed.cfg
*.egg

# Virtual environments
venv
env
ENV
env.bak
venv.bak

# IDE
.vscode
.idea
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db

# Output directories
output/*
cache/*
logs/*
static/*

# Temporary files
*.tmp
*.temp

# Environment files
.env
.env.local
.env.development
.env.production

# Testing
.coverage
.pytest_cache
.tox

# Deployment
docker-compose.override.yml
```

### .env.example
```bash
# GPU Configuration
CUDA_VISIBLE_DEVICES=0
NVIDIA_VISIBLE_DEVICES=all

# Application Settings
MAX_CONCURRENT_JOBS=2
LOG_LEVEL=INFO
ENVIRONMENT=production

# Paths
OUTPUT_DIR=/app/output
CACHE_DIR=/app/cache
STATIC_DIR=/app/static

# Redis Configuration
REDIS_URL=redis://redis:6379

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
WORKERS=4

# Frontend Configuration
VITE_API_BASE_URL=http://localhost:8000
VITE_UPLOAD_MAX_SIZE=50

# Security (Optional)
# JWT_SECRET=your-secret-key
# OPENAI_API_KEY=your-openai-key
```

## Build and Deployment Instructions

### Prerequisites
1. **Docker & Docker Compose**: Install from [docker.com](https://www.docker.com/)
2. **NVIDIA Docker Runtime** (for GPU support): Install nvidia-container-toolkit
3. **Git**: For cloning the repository

### Quick Start Deployment

#### 1. Prepare Environment
```bash
# Clone repository
git clone <your-repo-url>
cd shap-e

# Create required directories
mkdir -p output cache logs

# Copy environment file
cp .env.example .env

# Edit .env file as needed
nano .env
```

#### 2. Build and Run (Demo Mode)
```bash
# Build all services
docker-compose build

# Start services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

#### 3. Access Application
```bash
# Web Interface
open http://localhost:3000

# API Documentation
open http://localhost:8000/docs

# Backend Direct Access
open http://localhost:8000
```

### Development Deployment

#### Hot Reloading Setup
```bash
# Start with development overrides
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up -d

# Monitor development logs
docker-compose logs -f backend frontend
```

#### Individual Service Testing
```bash
# Test backend only
docker-compose up backend redis

# Test frontend only (requires backend running)
docker-compose up frontend

# Shell into backend container
docker-compose exec backend bash

# Shell into frontend container
docker-compose exec frontend sh
```

### Production Deployment

#### 1. Production Configuration
```bash
# Create production environment file
cp .env.example .env.production

# Edit production settings
nano .env.production
```

#### 2. Build Production Images
```bash
# Build with production optimizations
docker-compose build --no-cache

# Tag images for registry
docker tag shapeforge_backend:latest your-registry/shapeforge-backend:v1.0
docker tag shapeforge_frontend:latest your-registry/shapeforge-frontend:v1.0
```

#### 3. Deploy to Production
```bash
# Start production services
docker-compose --env-file .env.production up -d

# Enable auto-restart
docker-compose --env-file .env.production up -d --restart unless-stopped
```

### GPU Support Setup

#### Install NVIDIA Container Toolkit
```bash
# Ubuntu/Debian
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg
echo "deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://nvidia.github.io/libnvidia-container/stable/deb/$(ARCH) /" | sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list
sudo apt-get update && sudo apt-get install -y nvidia-container-toolkit
sudo systemctl restart docker

# Test GPU access
docker run --rm --gpus all nvidia/cuda:11.8-base-ubuntu20.04 nvidia-smi
```

### Monitoring and Maintenance

#### Health Checks
```bash
# Check service health
docker-compose ps

# Detailed health status
docker inspect shapeforge-backend --format='{{.State.Health.Status}}'

# View health check logs
docker inspect shapeforge-backend --format='{{range .State.Health.Log}}{{.Output}}{{end}}'
```

#### Resource Monitoring
```bash
# Monitor resource usage
docker stats

# Check container logs
docker-compose logs --tail=100 backend

# Monitor disk usage
du -sh output/ cache/ logs/
```

#### Backup and Cleanup
```bash
# Backup generated models
tar -czf backup-$(date +%Y%m%d).tar.gz output/

# Clean old models (older than 30 days)
find output/ -name "*.obj" -mtime +30 -delete
find output/ -name "*.fbx" -mtime +30 -delete

# Clean Docker resources
docker system prune -f
docker volume prune -f
```

### Troubleshooting

#### Common Issues

**1. Container Won't Start**
```bash
# Check container logs
docker-compose logs backend

# Inspect container configuration
docker inspect shapeforge-backend

# Check resource limits
docker stats --no-stream
```

**2. GPU Not Detected**
```bash
# Verify GPU access
docker run --rm --gpus all nvidia/cuda:11.8-base-ubuntu20.04 nvidia-smi

# Check NVIDIA runtime
docker info | grep nvidia

# Restart Docker daemon
sudo systemctl restart docker
```

**3. Permission Issues**
```bash
# Fix volume permissions
sudo chown -R $USER:$USER output/ cache/ logs/
chmod 755 output/ cache/ logs/

# Check container user
docker-compose exec backend id
```

**4. Memory Issues**
```bash
# Monitor memory usage
docker stats --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.MemPerc}}"

# Increase memory limits in docker-compose.yml
# Add swap if needed
sudo fallocate -l 4G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

### Testing the Deployment

#### Functional Testing
```bash
# Test API endpoint
curl -X POST "http://localhost:8000/api/generate" \
     -H "Content-Type: application/json" \
     -d '{"prompt": "a wooden chair", "target_format": "obj"}'

# Test frontend
curl -f http://localhost:3000

# Test model generation
curl -X POST "http://localhost:8000/api/generate" \
     -H "Content-Type: application/json" \
     -d '{"prompt": "a red car"}' | jq '.job_id'
```

#### Load Testing
```bash
# Install Apache Bench
sudo apt-get install apache2-utils

# Basic load test
ab -n 100 -c 10 http://localhost:3000/

# API load test
ab -n 50 -c 5 -p post_data.json -T application/json http://localhost:8000/api/generate
```

#### Performance Monitoring
```bash
# Monitor container performance
docker stats --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.NetIO}}\t{{.BlockIO}}"

# Check response times
time curl -s http://localhost:8000/health > /dev/null

# Monitor generation times
tail -f logs/app.log | grep "generation_time"
```