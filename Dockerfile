# ==============================================================================
# AgroVision AI — Production Docker Container for Cloud Deployment
# Compatible with: Hugging Face Spaces (Port 7860) & Render (Dynamic $PORT)
# ==============================================================================

FROM python:3.11-slim

# Prevent Python from writing .pyc files and enable unbuffered logging
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=7860 \
    HOST=0.0.0.0

# Install minimal OS dependencies needed for imaging libraries (libgl, libgomp)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Create a non-root user (Required by Hugging Face Spaces; UID 1000)
RUN useradd -m -u 1000 user
ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH

WORKDIR /app

# Upgrade pip
RUN pip install --no-cache-dir --upgrade pip

# Install CPU-only PyTorch & Torchvision first (saves ~2GB of CUDA bloat)
RUN pip install --no-cache-dir \
    torch torchvision \
    --index-url https://download.pytorch.org/whl/cpu

# Copy and install application dependencies
COPY --chown=user:user requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source code
COPY --chown=user:user . .

# Ensure upload directory exists and is writable by non-root user
RUN mkdir -p /app/uploads /app/model_assets && \
    chown -R user:user /app

# Switch to non-root user
USER user

# Expose ports (7860 for Hugging Face Spaces, 10000 for Render, 5000 for local)
EXPOSE 7860 10000 5000

# Start with production WSGI server (Gunicorn)
# Uses 1 worker with 4 threads to prevent PyTorch model memory duplication in RAM
CMD exec gunicorn --bind "0.0.0.0:${PORT}" --workers 1 --threads 4 --timeout 120 app:app
