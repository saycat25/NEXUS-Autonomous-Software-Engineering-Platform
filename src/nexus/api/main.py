"""NEXUS HTTP API. Bind to localhost until authentication is implemented."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from nexus.core.config import get_settings
from nexus.repository_engine.scanner import (
    RepositoryScanner,
    WorkspaceBoundaryError,
    resolve_workspace_path,
)


class RepositoryScanRequest(BaseModel):
    path: str = Field(min_length=1, max_length=500)


class HealthResponse(BaseModel):
    status: str
    service: str
    environment: str


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    get_settings()
    yield


app = FastAPI(
    title="NEXUS — Autonomous Software Engineering Platform",
    version="0.1.0",
    description="Local-first software engineering automation powered by DeepSeek.",
    lifespan=lifespan,
)


@app.get("/health", response_model=HealthResponse, tags=["operations"])
async def health() -> HealthResponse:
    settings = get_settings()
    return HealthResponse(status="ok", service="nexus-api", environment=settings.environment)


@app.post("/api/v1/repositories/scan", tags=["repository-intelligence"])
async def scan_repository(request: RepositoryScanRequest) -> dict[str, object]:
    settings = get_settings()
    try:
        repository = resolve_workspace_path(settings.workspace_root, request.path)
        result = RepositoryScanner(
            max_files=settings.max_scan_files,
            max_file_bytes=settings.max_file_bytes,
        ).scan(repository)
    except (WorkspaceBoundaryError, ValueError, OSError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return result.to_dict()
