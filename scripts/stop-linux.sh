#!/usr/bin/env bash
set -euo pipefail

CONTAINER_NAME="pm-app"

if docker rm -f "$CONTAINER_NAME" 2>/dev/null; then
  echo "Stopped $CONTAINER_NAME"
else
  echo "Container $CONTAINER_NAME was not running"
fi
