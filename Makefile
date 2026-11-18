.PHONY: install infra-up infra-down api test lint format

install:
	uv sync --group dev

infra-up:
	docker compose -f infra/docker-compose.yml up -d

infra-down:
	docker compose -f infra/docker-compose.yml down

api:
	uv run uvicorn nexus.api.main:app --app-dir src --host 127.0.0.1 --port 8000 --reload

test:
	uv run pytest -q

lint:
	uv run ruff check .

format:
	uv run ruff format .
