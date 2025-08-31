#!/bin/bash

# Test script to diagnose Docker build issues

echo "🔍 Diagnosing Docker build environment..."

# Check Docker
echo "Docker version:"
docker --version

echo -e "\nDocker info:"
docker info | head -10

# Test basic Docker functionality
echo -e "\nTesting basic Docker functionality..."
docker run --rm hello-world

# Test NVIDIA runtime
echo -e "\nTesting NVIDIA Docker runtime..."
if docker run --rm --gpus all nvidia/cuda:11.7.1-runtime-ubuntu20.04 nvidia-smi; then
    echo "✅ NVIDIA Docker runtime works"
else
    echo "❌ NVIDIA Docker runtime not available"
fi

# Test base image availability
echo -e "\nTesting base image availability..."
echo "Trying to pull CUDA 11.7.1 runtime image..."
if docker pull nvidia/cuda:11.7.1-runtime-ubuntu20.04; then
    echo "✅ CUDA runtime image available"
else
    echo "❌ CUDA runtime image not available"
fi

echo "Trying to pull CUDA 11.7.1 devel image..."
if docker pull nvidia/cuda:11.7.1-devel-ubuntu20.04; then
    echo "✅ CUDA devel image available"  
else
    echo "❌ CUDA devel image not available"
fi

echo "Trying to pull Ubuntu 20.04..."
if docker pull ubuntu:20.04; then
    echo "✅ Ubuntu 20.04 image available"
else
    echo "❌ Ubuntu 20.04 image not available"
fi

echo -e "\nDiagnosis complete!"