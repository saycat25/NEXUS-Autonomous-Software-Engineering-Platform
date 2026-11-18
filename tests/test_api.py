from pathlib import Path
from fastapi.testclient import TestClient
from nexus.api.main import app
from nexus.core.config import Settings

def test_health_endpoint(monkeypatch, tmp_path: Path) -> None:
    settings = Settings(workspace_root=tmp_path)
    monkeypatch.setattr("nexus.api.main.get_settings", lambda: settings)
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_scan_endpoint_returns_symbols(monkeypatch, tmp_path: Path) -> None:
    repo = tmp_path / "demo"; repo.mkdir()
    (repo / "app.py").write_text("def run(): pass\n", encoding="utf-8")
    settings = Settings(workspace_root=tmp_path)
    monkeypatch.setattr("nexus.api.main.get_settings", lambda: settings)
    with TestClient(app) as client:
        response = client.post("/api/v1/repositories/scan", json={"path": "demo"})
    assert response.status_code == 200
    assert response.json()["python_files"] == 1
    assert response.json()["files"][0]["symbols"][0]["name"] == "run"

def test_scan_endpoint_rejects_path_traversal(monkeypatch, tmp_path: Path) -> None:
    settings = Settings(workspace_root=tmp_path)
    monkeypatch.setattr("nexus.api.main.get_settings", lambda: settings)
    with TestClient(app) as client:
        response = client.post("/api/v1/repositories/scan", json={"path": "../"})
    assert response.status_code == 400
