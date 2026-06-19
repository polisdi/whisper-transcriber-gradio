#!/usr/bin/env bash
set -e

# Use Docker Engine socket (not Docker Desktop) for GPU passthrough support
export DOCKER_HOST=unix:///var/run/docker.sock

IMAGE="whisper-transcriber"
CONTAINER="whisper-transcriber-app"

echo "Removing Docker container and image: $CONTAINER and $IMAGE ..."
docker rm -f "$CONTAINER" 2>/dev/null || true
docker rmi "$IMAGE" 2>/dev/null || true
echo "Cleanup complete."
