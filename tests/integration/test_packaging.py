"""Sanity checks for the packaging and production run configuration."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_packaging_files_exist():
    for name in ("Dockerfile", "gunicorn.conf.py", "Procfile", ".dockerignore"):
        assert (ROOT / name).is_file(), f"missing {name}"


def test_gunicorn_config_is_valid_python():
    result = subprocess.run(
        [sys.executable, "-c", "compile(open('gunicorn.conf.py').read(), 'g', 'exec')"],
        cwd=ROOT, capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr


def test_gunicorn_config_uses_uvicorn_worker():
    import importlib.util

    spec = importlib.util.spec_from_file_location("gconf", ROOT / "gunicorn.conf.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.worker_class == "uvicorn.workers.UvicornWorker"
    assert module.workers >= 1
    assert module.bind.endswith(":8000") or ":" in module.bind


def test_procfile_starts_gunicorn():
    text = (ROOT / "Procfile").read_text()
    assert "gunicorn" in text
    assert "app.main:app" in text


def test_dockerfile_targets_app():
    text = (ROOT / "Dockerfile").read_text()
    assert "app.main:app" in text
    assert "requirements.txt" in text


def test_uvicorn_worker_importable():
    # The worker class the production server relies on must be importable.
    import uvicorn.workers  # noqa: F401
