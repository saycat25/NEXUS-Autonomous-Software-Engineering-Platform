# NEXUS — Autonomous Software Engineering Platform

**Local-first autonomous software engineering foundation powered by Python and DeepSeek.**

[English](README.md) | [Português (Brasil)](README.pt-BR.md)

NEXUS is being developed as a controlled software-engineering system: it will inspect repositories, plan changes, implement patches in isolated workspaces, validate them and prepare reviewable GitHub pull requests. The model proposes; deterministic services enforce permissions and execute approved operations.

> **Current status: Milestone 0.1.** This repository contains the API foundation, read-only Python repository scanner, DeepSeek gateway, local development dependencies and automated quality checks. It is not yet an autonomous coding agent and does not execute repository code.

## Current capabilities

- FastAPI health endpoint.
- Workspace listing endpoint that does not follow symlinks.
- Workspace-bounded repository scan endpoint.
- Responsive local web dashboard for selecting and scanning projects in a browser.
- Installable CLI with `nexus doctor`, `nexus workspaces` and `nexus scan` commands.
- Python AST extraction for classes, functions, parent relationships and imports.
- File-count and file-size limits; symlink and common generated-directory exclusions.
- DeepSeek text completion and JSON-mode response validation through one gateway.
- Local PostgreSQL, Redis and MinIO development services.
- GitHub Actions CI for linting, tests and type checking.

## Architecture principles

1. **Model / execution separation:** LLM output is untrusted input, never an authorization decision.
2. **Least privilege:** agents receive narrowly scoped tools, not unrestricted shell or host access.
3. **Read-only discovery:** repository analysis does not import or execute target code.
4. **Durable orchestration:** long-running workflows will use Temporal with explicit retries, timeouts and checkpoints.
5. **Independent verification:** generated patches must pass tests, security checks and independent review.
6. **Human approval:** publishing changes and high-impact operations require approval.
7. **Local-first:** the initial development environment runs locally; cloud workers are a later scaling step.

## Requirements

- Python 3.12 or 3.13
- [uv](https://docs.astral.sh/uv/)
- Git
- Docker Desktop / Docker Engine (only for local infrastructure services)
- DeepSeek API key (only for model-backed features)

## Quick start

```bash
cp .env.example .env
uv sync --group dev
docker compose -f infra/docker-compose.yml up -d
uv run uvicorn nexus.api.main:app --app-dir src --host 127.0.0.1 --port 8000 --reload
```

Local dashboard: http://127.0.0.1:8000/

API documentation: http://127.0.0.1:8000/docs

Health check: http://127.0.0.1:8000/health

Use the CLI for environment checks and repository analysis:

```bash
uv run nexus doctor
uv run nexus workspaces
uv run nexus scan my-python-project
```

`doctor` checks the local environment without printing credentials; `workspaces` lists available project folders; `scan` prints static-analysis metadata as JSON.

Place a repository inside `workspaces/`, then scan it:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/repositories/scan \
  -H 'Content-Type: application/json' \
  -d '{"path":"my-python-project"}'
```

## Quality checks

```bash
uv run ruff check .
uv run pytest -q
uv run mypy src/nexus
```

## Configuration

Copy `.env.example` to `.env`. Set `DEEPSEEK_API_KEY` locally; never commit `.env` or credentials. Model identifiers and provider configuration are centralized in `nexus.core.config`.

## Security warning

The current API has no user authentication and is intended for localhost only. Do not expose it publicly. No repository code is executed. See [Security](docs/SECURITY.md) before deploying or connecting sensitive repositories.

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Roadmap](docs/ROADMAP.md)
- [Implementation plan](docs/IMPLEMENTATION_PLAN.md)
- [Hosting research](docs/HOSTING_RESEARCH.md)
- [Security model](docs/SECURITY.md)

## License

All rights reserved. This repository is public, but no license granting reuse is included.
