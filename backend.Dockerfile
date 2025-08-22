# Backend Dockerfile
FROM python:3.11-slim-bullseye AS base

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PIP_NO_CACHE_DIR=1
ENV PIP_DISABLE_PIP_VERSION_CHECK=1
ENV PIP_TIMEOUT=300
ENV PIP_RETRIES=5
ENV DEBIAN_FRONTEND=noninteractive

# Configure APT for better network reliability
RUN echo 'Acquire::Retries "3";' > /etc/apt/apt.conf.d/80-retries && \
    echo 'Acquire::http::Timeout "300";' >> /etc/apt/apt.conf.d/80-retries && \
    echo 'Acquire::https::Timeout "300";' >> /etc/apt/apt.conf.d/80-retries

# Install system dependencies with retry logic and better error handling
RUN for i in 1 2 3; do \
        apt-get update && \
        apt-get install -y --no-install-recommends \
            gcc \
            g++ \
            libc-dev \
            pkg-config \
            curl \
            wget \
            ca-certificates \
        && break || \
        (echo "Attempt $i failed, retrying in 10 seconds..." && sleep 10); \
    done && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*

# Development stage
FROM base AS development

WORKDIR /app

# Upgrade pip with retry logic
RUN python -m pip install --upgrade pip

# Install Python dependencies with improved error handling
COPY requirements.txt .
RUN for i in 1 2 3; do \
        pip install --no-cache-dir --timeout=300 --retries=5 -r requirements.txt && break || \
        (echo "Requirements installation attempt $i failed, retrying in 15 seconds..." && sleep 15); \
    done

# Install development dependencies
COPY requirements-dev.txt .
RUN for i in 1 2 3; do \
        pip install --no-cache-dir --timeout=300 --retries=5 -r requirements-dev.txt && break || \
        (echo "Dev requirements installation attempt $i failed, retrying in 15 seconds..." && sleep 15); \
    done

# Copy backend source code
COPY backend/ .

# Create non-root user
RUN useradd --create-home --shell /bin/bash app \
    && chown -R app:app /app
USER app

# Expose port
EXPOSE 8000

# Start development server with hot reload
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

# Production stage
FROM base AS production

WORKDIR /app

# Upgrade pip with retry logic
RUN python -m pip install --upgrade pip

# Install Python dependencies with improved error handling
COPY requirements.txt .
RUN for i in 1 2 3; do \
        pip install --no-cache-dir --timeout=300 --retries=5 -r requirements.txt && break || \
        (echo "Requirements installation attempt $i failed, retrying in 15 seconds..." && sleep 15); \
    done

# Copy backend source code
COPY backend/ .

# Create non-root user
RUN useradd --create-home --shell /bin/bash app \
    && chown -R app:app /app
USER app

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD curl -f http://localhost:8000/health || python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1

# Expose port
EXPOSE 8000

# Start production server
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
