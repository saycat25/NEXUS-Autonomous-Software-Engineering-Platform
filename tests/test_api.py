from pathlib import Path

from fastapi.testclient import TestClient

from nexus.api.main import app
from nexus.core.config import Settings


def patch_settings(monkeypatch, workspace: Path) -> None:
    settings = Settings(workspace_root=workspace)
    monkeypatch.setattr("nexus.api.main.get_settings", lambda: settings)


def test_health_endpoint(monkeypatch, tmp_path: Path) -> None:
    patch_settings(monkeypatch, tmp_path)
    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_dashboard_is_served(monkeypatch, tmp_path: Path) -> None:
    patch_settings(monkeypatch, tmp_path)
    with TestClient(app) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert "NEXUS" in response.text
    assert 'id="scan-form"' in response.text


def test_workspace_endpoint_lists_only_real_visible_directories(
    monkeypatch, tmp_path: Path
) -> None:
    (tmp_path / "alpha").mkdir()
    (tmp_path / ".hidden").mkdir()
    (tmp_path / "notes.txt").write_text("not a project directory", encoding="utf-8")
    external = tmp_path.parent / f"{tmp_path.name}-external"
    external.mkdir()
    (tmp_path / "external-link").symlink_to(external, target_is_directory=True)
    patch_settings(monkeypatch, tmp_path)

    with TestClient(app) as client:
        response = client.get("/api/v1/workspaces")

    assert response.status_code == 200
    assert response.json() == {"items": [{"name": "alpha"}]}


def test_scan_endpoint_returns_symbols(monkeypatch, tmp_path: Path) -> None:
    repo = tmp_path / "demo"
    repo.mkdir()
    (repo / "app.py").write_text("def run(): pass\n", encoding="utf-8")
    patch_settings(monkeypatch, tmp_path)

    with TestClient(app) as client:
        response = client.post("/api/v1/repositories/scan", json={"path": "demo"})

    assert response.status_code == 200
    assert response.json()["python_files"] == 1
    assert response.json()["files"][0]["symbols"][0]["name"] == "run"


def test_scan_endpoint_rejects_path_traversal(monkeypatch, tmp_path: Path) -> None:
    patch_settings(monkeypatch, tmp_path)

    with TestClient(app) as client:
        response = client.post("/api/v1/repositories/scan", json={"path": "../"})

    assert response.status_code == 400
