# Developer convenience targets.
.PHONY: install dev test run lint docker-build docker-run clean

install:
	pip install -r requirements.txt

dev:
	pip install -r requirements-dev.txt

test:
	pytest

run:
	python -m app.cli run --reload

lint:
	python -m compileall app

docker-build:
	docker build -t cooking-companion .

docker-run:
	docker run --rm -p 8000:8000 cooking-companion

clean:
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
	rm -rf .pytest_cache *.db
