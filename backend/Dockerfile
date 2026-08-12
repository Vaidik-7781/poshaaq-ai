# ── POSHAAQ.AI Backend — Dockerfile ──────────────────────────────────────────
# Optimized for HuggingFace Spaces (free GPU tier)
# Port: 7860 (HF Spaces default)
#
# Deploy:
#   1. Create HuggingFace Space (Docker SDK)
#   2. Push this repo to the Space
#   3. Add all .env vars as Space Secrets
#   4. HF auto-builds and exposes on port 7860

FROM python:3.11-slim

# ── System dependencies ────────────────────────────────────────────────────────
# OpenCV, MediaPipe, and rembg need these native libs
RUN apt-get update && apt-get install -y --no-install-recommends \
    libglib2.0-0 \
    libsm6 \
    libxrender1 \
    libxext6 \
    libgl1-mesa-glx \
    libgstreamer1.0-0 \
    libgstreamer-plugins-base1.0-0 \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# ── App directory ──────────────────────────────────────────────────────────────
WORKDIR /app

# ── Install Python deps ────────────────────────────────────────────────────────
# Copy requirements first (Docker layer cache — only reinstall when changed)
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# ── Copy application ───────────────────────────────────────────────────────────
COPY . .

# ── Create non-root user (security best practice) ─────────────────────────────
RUN useradd -m -u 1000 poshaaq && chown -R poshaaq:poshaaq /app
USER poshaaq

# ── Pre-download rembg model (avoids cold-start delay) ────────────────────────
RUN python -c "from rembg import new_session; new_session('u2net')" || true

# ── HuggingFace Spaces uses port 7860 ─────────────────────────────────────────
EXPOSE 7860

# ── Health check ──────────────────────────────────────────────────────────────
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD python -c "import httpx; httpx.get('http://localhost:7860/health').raise_for_status()"

# ── Start server ──────────────────────────────────────────────────────────────
CMD ["uvicorn", "main:app", \
     "--host", "0.0.0.0", \
     "--port", "7860", \
     "--workers", "1", \
     "--timeout-keep-alive", "120"]
