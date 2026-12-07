""""NEXUS HTTP API. Bind to localhost until authentication is implemented."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from nexus.core.config import get_settings
from nexus.repository_engine.scanner import (
    RepositoryScanner,
    WorkspaceBoundaryError,
    resolve_workspace_path,
)

WEB_DIR = Path(__file__).resolve().parent.parent / "web"


class RepositoryScanRequest(BaseModel):
    path: str = Field(min_length=1, max_length=500)


class HealthResponse(BaseModel):
    status: str
    service: str
    environment: str


class WorkspaceItem(BaseModel):
    name: str


class WorkspaceListResponse(BaseModel):
    items: list[WorkspaceItem]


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


@app.get(
    "/api/v1/workspaces",
    response_model=WorkspaceListResponse,
    tags=["repository-intelligence"],
)
async def list_workspaces() -> WorkspaceListResponse:
    """List visible workspace directories without following symlinks."""
    root = get_settings().workspace_root
    try:
        names = sorted(
            (
                entry.name
                for entry in root.iterdir()
                if not entry.name.startswith(".")
                and not entry.is_symlink()
                and entry.is_dir()
            ),
            key=str.casefold,
        )
    except OSError as exc:
        raise HTTPException(
            status_code=500,
            detail="Unable to list the configured workspace directory",
        ) from exc
    return WorkspaceListResponse(items=[WorkspaceItem(name=name) for name in names])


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


app.mount("/", StaticFiles(directory=str(WEB_DIR), html=True), name="dashboard")
