#!/usr/bin/env bash
# Identity Service startup script
set -euo pipefail

echo "Starting identity-service..."

# Install shared library in editable mode if available
if [ -d "../tp360-shared" ]; then
    pip install -e ../tp360-shared --quiet
fi

# Install service dependencies
pip install -r requirements.txt --quiet

# Run the service
exec uvicorn app.main:app \
    --host "${SERVICE_HOST:-0.0.0.0}" \
    --port "${SERVICE_PORT:-8004}" \
    --reload \
    --log-level "${LOG_LEVEL:-info}"
