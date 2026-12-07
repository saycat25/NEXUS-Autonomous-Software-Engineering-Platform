from pathlib import Path

import pytest

from nexus.repository_engine.scanner import (
    RepositoryScanner,
    WorkspaceBoundaryError,
    resolve_workspace_path,
)


def test_scanner_extracts_nested_symbols_and_imports(tmp_path: Path) -> None:
    repo = tmp_path / "sample"
    repo.mkdir()
    source = (
        "from pathlib import Path\n"
        "import os as operating_system\n"
        "class UserService:\n"
        "    async def create_user(self):\n"
        "        return True\n"
        "def helper():\n"
        "    def nested(): pass\n"
        "    pass\n"
    )
    (repo / "service.py").write_text(source, encoding="utf-8")

    result = RepositoryScanner().scan(repo)

    assert result.files_scanned == 1
    assert result.python_files == 1
    file = result.files[0]
    assert {symbol.name for symbol in file.symbols} == {
        "UserService",
        "create_user",
        "helper",
    }
    assert file.symbols[1].parent == "UserService"
    assert {item.module for item in file.imports} == {"pathlib", "os"}


def test_workspace_boundary_rejects_parent_directory(tmp_path: Path) -> None:
    workspace = tmp_path / "workspaces"
    workspace.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()

    with pytest.raises(WorkspaceBoundaryError):
        resolve_workspace_path(workspace, "../outside")


def test_workspace_boundary_rejects_symlink_escape(tmp_path: Path) -> None:
    workspace = tmp_path / "workspaces"
    workspace.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    (workspace / "escape").symlink_to(outside, target_is_directory=True)

    with pytest.raises(WorkspaceBoundaryError):
        resolve_workspace_path(workspace, "escape")


def test_scanner_skips_ignored_directories_and_symlinks(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    (repo / ".venv").mkdir(parents=True)
    (repo / ".venv" / "ignored.py").write_text(
        "def nope(): pass\n",
        encoding="utf-8",
    )
    (repo / "main.py").write_text("def hello(): pass\n", encoding="utf-8")
    external = tmp_path / "external.py"
    external.write_text("def leaked(): pass\n", encoding="utf-8")
    (repo / "linked.py").symlink_to(external)

    result = RepositoryScanner().scan(repo)

    assert result.python_files == 1
    assert result.files[0].path == "main.py"


def test_scanner_reports_syntax_error_without_crashing(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "broken.py").write_text("def broken(:\n", encoding="utf-8")

    result = RepositoryScanner().scan(repo)

    assert result.files[0].parse_error.startswith("SyntaxError:")
    assert result.files[0].symbols == ()


def test_scanner_enforces_file_and_byte_limits(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "a.py").write_text("x = 1\n", encoding="utf-8")
    (repo / "b.py").write_text("x = 2\n", encoding="utf-8")

    result = RepositoryScanner(max_files=1, max_file_bytes=1).scan(repo)

    assert result.files_scanned == 1
    assert result.truncated is True
    assert result.files[0].parse_error == "File exceeds configured scan size limit"


def test_resolve_requires_existing_directory(tmp_path: Path) -> None:
    workspace = tmp_path / "workspaces"
    workspace.mkdir()

    with pytest.raises(WorkspaceBoundaryError):
        resolve_workspace_path(workspace, "missing")


def test_scanner_rejects_invalid_limits() -> None:
    with pytest.raises(ValueError):
        RepositoryScanner(max_files=0)
