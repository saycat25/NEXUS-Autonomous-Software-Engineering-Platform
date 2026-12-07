import json
from pathlib import Path

from nexus.cli import main
from nexus.core.config import Settings


def test_cli_workspaces_lists_visible_directories(monkeypatch, tmp_path: Path, capsys) -> None:
    (tmp_path / "project-a").mkdir()
    (tmp_path / ".hidden").mkdir()
    (tmp_path / "document.txt").write_text("not a directory", encoding="utf-8")
    monkeypatch.setattr(
        "nexus.cli.get_settings",
        lambda: Settings(workspace_root=tmp_path),
    )

    exit_code = main(["workspaces"])
    output = json.loads(capsys.readouterr().out)

    assert exit_code == 0
    assert output["items"] == ["project-a"]


def test_cli_scan_returns_repository_metadata(monkeypatch, tmp_path: Path, capsys) -> None:
    repository = tmp_path / "sample"
    repository.mkdir()
    (repository / "main.py").write_text("class App: pass\n", encoding="utf-8")
    monkeypatch.setattr(
        "nexus.cli.get_settings",
        lambda: Settings(workspace_root=tmp_path),
    )

    exit_code = main(["scan", "sample"])
    output = json.loads(capsys.readouterr().out)

    assert exit_code == 0
    assert output["repository"] == "sample"
    assert output["python_files"] == 1


def test_cli_scan_rejects_paths_outside_workspace(
    monkeypatch, tmp_path: Path, capsys
) -> None:
    monkeypatch.setattr(
        "nexus.cli.get_settings",
        lambda: Settings(workspace_root=tmp_path),
    )

    exit_code = main(["scan", "../outside"])
    error = capsys.readouterr().err

    assert exit_code == 2
    assert "Falha na análise" in error


def test_cli_doctor_does_not_print_api_key(monkeypatch, tmp_path: Path, capsys) -> None:
    settings = Settings(workspace_root=tmp_path, deepseek_api_key="do-not-print-this")
    monkeypatch.setattr("nexus.cli.get_settings", lambda: settings)

    exit_code = main(["doctor"])
    output = capsys.readouterr().out

    assert exit_code == 0
    assert "deepseek_api_key_configured" in output
    assert "do-not-print-this" not in output
