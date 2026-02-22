#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
FRONTEND_DIR="$ROOT_DIR/fieldstack-garmin-frontend"
BACKEND_BUILD_DIR="$ROOT_DIR/flask-backend/build"

cd "$FRONTEND_DIR"
npm run build

rm -rf "$BACKEND_BUILD_DIR"
cp -a "$FRONTEND_DIR/build" "$BACKEND_BUILD_DIR"

echo "Synced React build to $BACKEND_BUILD_DIR"
