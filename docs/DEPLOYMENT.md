# Deployment

The application is a standard ASGI app (`app.main:app`) served in production by
**Gunicorn** with **Uvicorn** workers.

## Container

```bash
docker build -t cooking-companion .
docker run --rm -p 8000:8000 \
  -e COOKING_SECRET_KEY="$(python -c 'import secrets;print(secrets.token_urlsafe(48))')" \
  -e COOKING_DATABASE_URL="sqlite:////app/media/cooking_companion.db" \
  -v cooking_media:/app/media \
  cooking-companion
```

The image runs as a non-root user, writes uploads under `/app/media/uploads`
(mount a volume to persist them), and exposes a container `HEALTHCHECK` against
`/api/health`.

## Process managers / PaaS

A `Procfile` is provided for Heroku-style platforms:

```
web: gunicorn -c gunicorn.conf.py app.main:app
```

## Configuration

All settings are environment variables prefixed `COOKING_` (see
[`.env.example`](../.env.example)). In production you **must** set a strong
`COOKING_SECRET_KEY`; the app refuses to start with the default value when
`COOKING_ENVIRONMENT=production`.

Tuning knobs: `PORT`, `WEB_CONCURRENCY` (worker count), `LOG_LEVEL`.
