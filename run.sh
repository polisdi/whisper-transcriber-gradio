#!/usr/bin/env bash
set -e

# Use Docker Engine socket (not Docker Desktop) for GPU passthrough support
export DOCKER_HOST=unix:///var/run/docker.sock

IMAGE="whisper-transcriber"
CONTAINER="whisper-transcriber-app"
OUTPUT_DIR="$(pwd)/output"

mkdir -p "$OUTPUT_DIR"

# Remove old container if it exists
docker rm -f "$CONTAINER" 2>/dev/null || true

echo "Starting $CONTAINER ..."
docker run \
    --name "$CONTAINER" \
    --gpus all \
    -it \
    -p 7860:7860 \
    -v "$OUTPUT_DIR":/app/output \
    "$IMAGE"

# App is available at http://localhost:7860
