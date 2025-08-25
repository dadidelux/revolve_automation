#!/bin/bash

# Docker Build and Push Script for Revolve Automation
# Usage: ./build-and-push.sh [your-dockerhub-username] [version-tag]

set -e

# Configuration
DOCKERHUB_USERNAME=${1:-"your-dockerhub-username"}
VERSION=${2:-"latest"}
IMAGE_NAME="revolve-automation"
FULL_IMAGE_NAME="${DOCKERHUB_USERNAME}/${IMAGE_NAME}"

echo "🚀 Building and pushing Docker image..."
echo "📦 Image: ${FULL_IMAGE_NAME}:${VERSION}"
echo "⏰ Started at: $(date)"

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Build the image
echo "🔨 Building Docker image..."
docker build -t "${FULL_IMAGE_NAME}:${VERSION}" .

# Tag as latest if version is not latest
if [ "$VERSION" != "latest" ]; then
    echo "🏷️  Tagging as latest..."
    docker tag "${FULL_IMAGE_NAME}:${VERSION}" "${FULL_IMAGE_NAME}:latest"
fi

# Login to Docker Hub (if not already logged in)
echo "🔐 Checking Docker Hub login..."
if ! docker info | grep -q "Username:"; then
    echo "Please login to Docker Hub:"
    docker login
fi

# Push the image
echo "📤 Pushing to Docker Hub..."
docker push "${FULL_IMAGE_NAME}:${VERSION}"

if [ "$VERSION" != "latest" ]; then
    docker push "${FULL_IMAGE_NAME}:latest"
fi

# Show image info
echo "✅ Build and push completed!"
echo "📋 Image details:"
docker images "${FULL_IMAGE_NAME}" --format "table {{.Repository}}\t{{.Tag}}\t{{.Size}}\t{{.CreatedAt}}"

echo ""
echo "🚀 To deploy on VPS, update docker-compose.yml with:"
echo "   image: ${FULL_IMAGE_NAME}:${VERSION}"
echo ""
echo "💡 Then run on VPS: docker-compose pull && docker-compose up -d"