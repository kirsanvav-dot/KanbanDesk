@echo off
setlocal

set CONTAINER_NAME=pm-app

docker rm -f %CONTAINER_NAME% 2>nul
if errorlevel 1 (
  echo Container %CONTAINER_NAME% was not running
) else (
  echo Stopped %CONTAINER_NAME%
)
