# syntax=docker/dockerfile:1

FROM python:3.12-slim AS base

# Keep Python lean and unbuffered for container logs.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Install dependencies first so the layer is cached across code changes.
COPY requirements.txt ./
RUN pip install --upgrade pip && pip install -r requirements.txt

# Copy the application source.
COPY app ./app
COPY gunicorn.conf.py ./

# Media is written at runtime; provide a directory and a non-root user.
RUN mkdir -p /app/media/uploads \
    && adduser --disabled-password --gecos "" appuser \
    && chown -R appuser:appuser /app
USER appuser

ENV COOKING_ENVIRONMENT=production \
    COOKING_MEDIA_ROOT=/app/media/uploads \
    PORT=8000

EXPOSE 8000

# Basic container healthcheck against the readiness endpoint.
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/api/health').status==200 else 1)"

CMD ["gunicorn", "-c", "gunicorn.conf.py", "app.main:app"]
