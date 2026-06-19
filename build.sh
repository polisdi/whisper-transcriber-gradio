#!/usr/bin/env bash
set -e

# Use Docker Engine socket (not Docker Desktop) for GPU passthrough support
export DOCKER_HOST=unix:///var/run/docker.sock

IMAGE="whisper-transcriber"
CONTAINER="whisper-transcriber-app"

# Detect host timezone (falls back to UTC if detection fails)
HOST_TZ=$(cat /etc/timezone 2>/dev/null || readlink /etc/localtime | sed 's#.*/zoneinfo/##' || echo "UTC")

echo "Building Docker image: $IMAGE (timezone: $HOST_TZ) ..."
docker build --build-arg TZ="$HOST_TZ" -t "$IMAGE" . "$@"
echo "Build complete."
