"""Gunicorn configuration for running the app in production.

Serves the ASGI application through Uvicorn workers. Values can be overridden
with the usual ``GUNICORN_*``/CLI options; the defaults are sensible for a
small container.
"""

import multiprocessing
import os

# Bind to all interfaces on the platform-provided port (PORT) or 8000.
bind = f"0.0.0.0:{os.getenv('PORT', '8000')}"

# One Uvicorn worker per CPU core (bounded), unless WEB_CONCURRENCY is set.
workers = int(os.getenv("WEB_CONCURRENCY", min(multiprocessing.cpu_count(), 4)))
worker_class = "uvicorn.workers.UvicornWorker"

# Recycle workers periodically to bound memory growth.
max_requests = 1000
max_requests_jitter = 100

timeout = 60
graceful_timeout = 30
keepalive = 5

accesslog = "-"
errorlog = "-"
loglevel = os.getenv("LOG_LEVEL", "info")
