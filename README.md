# Whisper Transcriber

Gradio web app that transcribes speech to text using **OpenAI Whisper large-v3-turbo**, running entirely in Docker with NVIDIA GPU acceleration.

## Features

- Record directly from microphone **or** upload an audio file
- Transcription output as plain text and downloadable `.srt` / `.txt` files, timestamped per run so previous transcriptions are never overwritten
- Model loaded once at startup — fast inference on subsequent requests
- Auto-detects language (or pin to a specific one via `LANGUAGE` in `app.py`)
- Docker image automatically picks up the host's timezone so output filenames match local time

## Requirements

- Docker Engine with NVIDIA Container Toolkit
- GPU with CUDA 12.4 support (e.g. RTX 4080)
- **Linux + Docker Desktop users:** GPU passthrough via CDI is unreliable on Docker Desktop. Use Docker Engine instead — `build.sh` and `run.sh` already set `DOCKER_HOST=unix:///var/run/docker.sock` to point at the Engine socket.

## Quick start

```bash
# 1. Build the image (downloads model weights into the image)
bash build.sh

# 2. Run
bash run.sh

# 3. Open in browser
http://localhost:7860
```

To remove the built image and container:

```bash
bash clean.sh
```

Transcribed files are saved to `./output/` on the host, named like `transcription_20260619_143205.srt` / `.txt`.

## Project structure

```
.
├── app.py              # Gradio app — main entry point
├── download_model.py   # Downloads Whisper weights (called during docker build)
├── requirements.txt    # Python dependencies
├── Dockerfile          # Docker image definition (GPU, timezone, model baked in)
├── build.sh            # Build helper (detects host timezone, sets Docker socket)
├── run.sh              # Run helper (GPU passthrough, Docker socket, output volume)
├── clean.sh           # Removes the built image and container
└── README.md
```

## Running locally (without Docker)

```bash
pip install -r requirements.txt
# Download model weights first
python download_model.py
# Then run the app
python app.py
```

## Troubleshooting

**`failed to discover GPU vendor from CDI: no known GPU vendor found`**
You're likely on Docker Desktop's socket instead of Docker Engine's. Either rerun with:
```bash
export DOCKER_HOST=unix:///var/run/docker.sock
```
or use `build.sh` / `run.sh`, which set this automatically.

**Output file timestamps don't match local time**
This means the image's timezone wasn't baked in correctly — rebuild with `bash build.sh --no-cache` and confirm the build log prints your correct timezone (e.g. `timezone: America/Toronto`).

**`ImportError: torchaudio is required to resample audio samples`**
Only relevant when running locally outside Docker — install with `pip install torchaudio` (already included in `requirements.txt` and the Docker image).

## Configuration

| Variable | Location | Default | Description |
|---|---|---|---|
| `MODEL_NAME` | `app.py` | `openai/whisper-large-v3-turbo` | Whisper model variant |
| `LANGUAGE` | `app.py` | `None` (auto) | Force transcription language, e.g. `"uk"`, `"ru"` |
| `OUTPUT_DIR` | env / Docker | `.` | Directory for output `.srt` / `.txt` files |
| `TZ` | Docker build arg | host-detected | Container timezone, auto-set by `build.sh` |

