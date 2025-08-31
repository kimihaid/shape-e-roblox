#!/bin/bash

# Docker Build Script for ShapeForge
# Builds all Docker images for the application

set -e

echo "🐋 Building ShapeForge Docker Images..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    print_error "Docker is not running. Please start Docker and try again."
    exit 1
fi

# Check if NVIDIA Docker support is available (optional)
if docker run --rm --gpus all nvidia/cuda:11.8-base-ubuntu20.04 nvidia-smi > /dev/null 2>&1; then
    print_success "NVIDIA Docker support detected"
    GPU_SUPPORT=true
else
    print_warning "NVIDIA Docker support not available. GPU acceleration will be disabled."
    GPU_SUPPORT=false
fi

# Create necessary directories
print_status "Creating necessary directories..."
mkdir -p output cache logs monitoring scripts static

# Build backend image
print_status "Building backend image..."
if docker build -f Dockerfile.backend -t shapeforge-backend:latest .; then
    print_success "Backend image built successfully"
else
    print_error "Failed to build backend image"
    exit 1
fi

# Build frontend image
print_status "Building frontend image..."
if docker build -f Dockerfile.frontend -t shapeforge-frontend:latest .; then
    print_success "Frontend image built successfully"
else
    print_error "Failed to build frontend image"
    exit 1
fi

# List built images
print_status "Built images:"
docker images | grep shapeforge

print_success "All Docker images built successfully!"
print_status "You can now run the application using:"
print_status "  ./docker-run.sh"
print_status "or"
print_status "  docker-compose up"