# ── Base image: PyTorch with CUDA 12.4 ──────────────────────────────────────
FROM pytorch/pytorch:2.4.0-cuda12.4-cudnn9-runtime

WORKDIR /app

# Timezone (passed in from build.sh, defaults to UTC if not provided)
ARG TZ=UTC
ENV TZ=${TZ}
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends tzdata \
    && rm -f /etc/localtime /etc/timezone \
    && ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone \
    && dpkg-reconfigure -f noninteractive tzdata \
    && rm -rf /var/lib/apt/lists/*

# System deps (ffmpeg not strictly needed for mic-only, but handy)
RUN apt-get update && apt-get install -y --no-install-recommends \
        ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Python deps
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Download model weights at build time so the container starts instantly
COPY download_model.py .
RUN python download_model.py

# Copy application
COPY app.py .

# Output files land here (mount a host dir to persist them)
ENV OUTPUT_DIR=/app/output
ENV PYTHONUNBUFFERED=1
RUN mkdir -p /app/output

EXPOSE 7860

CMD ["python", "app.py"]
