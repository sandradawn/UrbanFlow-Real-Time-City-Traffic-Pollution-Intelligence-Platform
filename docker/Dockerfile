# ─── UrbanFlow Dockerfile ─────────────────────────────────────────────────────
# Multi-stage build for a lean production image.
# Stage 1: Build — install all Python deps
# Stage 2: Runtime — minimal Python image with only runtime files
# ─────────────────────────────────────────────────────────────────────────────

# ──── Stage 1: Builder ────────────────────────────────────────────────────────
FROM python:3.11-slim AS builder

WORKDIR /app

# Install build tools for native extensions (XGBoost, TF, etc.)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    gcc \
    g++ \
    libffi-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install into /install prefix
COPY requirements.txt .
RUN pip install --upgrade pip && \
    pip install --prefix=/install --no-cache-dir -r requirements.txt


# ──── Stage 2: Runtime ────────────────────────────────────────────────────────
FROM python:3.11-slim AS runtime

WORKDIR /app

# Copy installed packages from builder
COPY --from=builder /install /usr/local

# Copy application source
COPY . .

# Create data directory (SQLite DB will be stored here)
RUN mkdir -p data logs saved_models

# Environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    FLASK_APP=app/app.py \
    FLASK_ENV=production

# Expose Flask port
EXPOSE 5000

# Default: run data pipeline then start Flask
CMD ["sh", "-c", "python run_pipeline.py && python app/app.py"]
