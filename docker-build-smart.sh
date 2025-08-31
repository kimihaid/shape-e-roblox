#!/bin/bash

# Smart Docker Build Script for ShapeForge
# Automatically detects GPU support and builds appropriate container

set -e

echo "🐋 Smart Building ShapeForge Docker Images..."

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

# Test for NVIDIA Docker runtime support
print_status "Testing GPU support..."
if docker run --rm --gpus all nvidia/cuda:11.7.1-runtime-ubuntu20.04 nvidia-smi > /dev/null 2>&1; then
    print_success "NVIDIA Docker runtime detected - building GPU-enabled image"
    DOCKERFILE="Dockerfile.backend"
    BUILD_TYPE="GPU-enabled"
else
    print_status "No NVIDIA Docker runtime - building CPU-only image"
    DOCKERFILE="Dockerfile.backend-cpu"
    BUILD_TYPE="CPU-only"
fi

# Create necessary directories
print_status "Creating necessary directories..."
mkdir -p output cache logs monitoring scripts static

# Build backend image with selected Dockerfile
print_status "Building $BUILD_TYPE backend image..."
if docker build -f $DOCKERFILE -t shapeforge-backend:latest .; then
    print_success "Backend image built successfully ($BUILD_TYPE)"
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
print_status "Backend type: $BUILD_TYPE"
print_status "You can now run the application using:"
print_status "  ./docker-run.sh"
print_status "or"
print_status "  docker-compose up"