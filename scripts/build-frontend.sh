#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

cd "$ROOT_DIR/frontend"
npm ci
npm run build

rm -rf "$ROOT_DIR/backend/static/"*
cp -r out/* "$ROOT_DIR/backend/static/"

echo "Frontend built and copied to backend/static/"
