@echo off
setlocal

set CONTAINER_NAME=pm-app
set IMAGE_NAME=pm-app
set PORT=8000
if not "%PM_PORT%"=="" set PORT=%PM_PORT%

cd /d "%~dp0\.."

echo Building Docker image...
docker build -t %IMAGE_NAME% .
if errorlevel 1 exit /b 1

docker rm -f %CONTAINER_NAME% 2>nul

echo Starting container on port %PORT%...
docker run -d --name %CONTAINER_NAME% -p %PORT%:8000 %IMAGE_NAME%
if errorlevel 1 exit /b 1

echo App running at http://localhost:%PORT%
echo Health check: http://localhost:%PORT%/api/health
