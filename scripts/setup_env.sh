#!/usr/bin/env bash
# Optional: copy .env.example to .env and export for local runs (without Docker)
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$PROJECT_ROOT"
if [[ ! -f .env ]]; then
  cp .env.example .env
  echo "Created .env from .env.example"
fi
echo "Project root: $PROJECT_ROOT"
echo "To run with Docker: docker compose up --build"
