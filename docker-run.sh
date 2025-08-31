#!/bin/bash

# Docker Run Script for ShapeForge
# Runs the complete ShapeForge application stack

set -e

echo "🚀 Starting ShapeForge Application..."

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

# Function to cleanup on exit
cleanup() {
    print_status "Shutting down services..."
    docker-compose down
}

# Set trap for cleanup
trap cleanup EXIT

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    print_error "Docker is not running. Please start Docker and try again."
    exit 1
fi

# Check if images exist
if ! docker image inspect shapeforge-backend:latest > /dev/null 2>&1; then
    print_warning "Backend image not found. Building images first..."
    ./docker-build.sh
fi

# Load environment variables
if [ -f ".env.docker" ]; then
    print_status "Loading Docker environment configuration..."
    export $(cat .env.docker | grep -v '^#' | xargs)
else
    print_warning "Docker environment file not found. Using defaults."
fi

# Create necessary directories
print_status "Creating necessary directories..."
mkdir -p output cache logs

# Set proper permissions for volumes
print_status "Setting directory permissions..."
chmod 755 output cache logs

# Start services
print_status "Starting services with Docker Compose..."

# Check if GPU support is available
if docker run --rm --gpus all nvidia/cuda:11.8-base-ubuntu20.04 nvidia-smi > /dev/null 2>&1; then
    print_success "GPU support available. Starting with GPU acceleration..."
    docker-compose up -d
else
    print_warning "No GPU support detected. Starting with CPU-only mode..."
    CUDA_VISIBLE_DEVICES="" docker-compose up -d
fi

# Wait for services to be healthy
print_status "Waiting for services to be healthy..."
sleep 10

# Check service status
print_status "Checking service status..."
docker-compose ps

# Show logs if any service failed
if docker-compose ps | grep -q "Exit"; then
    print_error "Some services failed to start. Showing logs..."
    docker-compose logs --tail=50
    exit 1
fi

print_success "ShapeForge is now running!"
print_status "Services available at:"
print_status "  📱 Frontend: http://localhost:3000"
print_status "  🔧 Backend API: http://localhost:8000"
print_status "  📊 API Docs: http://localhost:8000/docs"
print_status "  🗃️  Redis: localhost:6379"

print_status "To view logs: docker-compose logs -f"
print_status "To stop: docker-compose down"

# Follow logs
print_status "Following logs (Ctrl+C to exit)..."
docker-compose logs -f