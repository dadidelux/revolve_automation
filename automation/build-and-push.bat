@echo off
REM Docker Build and Push Script for Revolve Automation (Windows)
REM Usage: build-and-push.bat [your-dockerhub-username] [version-tag]

setlocal enabledelayedexpansion

REM Configuration
set "DOCKERHUB_USERNAME=%~1"
if "%DOCKERHUB_USERNAME%"=="" set "DOCKERHUB_USERNAME=your-dockerhub-username"

set "VERSION=%~2"
if "%VERSION%"=="" set "VERSION=latest"

set "IMAGE_NAME=revolve-automation"
set "FULL_IMAGE_NAME=%DOCKERHUB_USERNAME%/%IMAGE_NAME%"

echo 🚀 Building and pushing Docker image...
echo 📦 Image: %FULL_IMAGE_NAME%:%VERSION%
echo ⏰ Started at: %date% %time%

REM Check if Docker is running
docker info >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker is not running. Please start Docker first.
    exit /b 1
)

REM Build the image
echo 🔨 Building Docker image...
docker build -t "%FULL_IMAGE_NAME%:%VERSION%" .
if errorlevel 1 (
    echo ❌ Build failed!
    exit /b 1
)

REM Tag as latest if version is not latest
if not "%VERSION%"=="latest" (
    echo 🏷️  Tagging as latest...
    docker tag "%FULL_IMAGE_NAME%:%VERSION%" "%FULL_IMAGE_NAME%:latest"
)

REM Login check and push
echo 🔐 Checking Docker Hub login...
echo 📤 Pushing to Docker Hub...
docker push "%FULL_IMAGE_NAME%:%VERSION%"
if errorlevel 1 (
    echo ❌ Push failed! Please login: docker login
    exit /b 1
)

if not "%VERSION%"=="latest" (
    docker push "%FULL_IMAGE_NAME%:latest"
)

REM Show success
echo ✅ Build and push completed!
echo 📋 Image: %FULL_IMAGE_NAME%:%VERSION%
echo.
echo 🚀 To deploy on VPS, update docker-compose.yml with:
echo    image: %FULL_IMAGE_NAME%:%VERSION%
echo.
echo 💡 Then run on VPS: docker-compose pull ^&^& docker-compose up -d
pause