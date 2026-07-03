#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
CONTAINER_NAME="pm-app"
IMAGE_NAME="pm-app"
PORT="${PM_PORT:-8000}"

cd "$ROOT_DIR"

echo "Building Docker image..."
docker build -t "$IMAGE_NAME" .

docker rm -f "$CONTAINER_NAME" 2>/dev/null || true

echo "Starting container on port $PORT..."
docker run -d --name "$CONTAINER_NAME" -p "${PORT}:8000" "$IMAGE_NAME"

echo "App running at http://localhost:${PORT}"
echo "Health check: http://localhost:${PORT}/api/health"
