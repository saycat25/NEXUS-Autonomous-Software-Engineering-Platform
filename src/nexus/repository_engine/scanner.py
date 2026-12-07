"""Bounded, read-only repository scanner. Target code is never imported or executed."""

from __future__ import annotations

import ast
import os
from dataclasses import asdict, dataclass
from pathlib import Path

IGNORED_DIRS = {
    ".git",
    ".hg",
    ".svn",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    "dist",
    "build",
    ".next",
    ".tox",
    ".nox",
    "site-packages",
    ".idea",
    ".vscode",
}


class WorkspaceBoundaryError(ValueError):
    """Raised when a requested repository escapes the configured workspace."""


@dataclass(frozen=True, slots=True)
class PythonSymbol:
    name: str
    kind: str
    line: int
    end_line: int | None
    parent: str | None = None


@dataclass(frozen=True, slots=True)
class ImportReference:
    module: str | None
    names: tuple[str, ...]
    level: int = 0


@dataclass(frozen=True, slots=True)
class ScannedFile:
    path: str
    size_bytes: int
    symbols: tuple[PythonSymbol, ...]
    imports: tuple[ImportReference, ...] = ()
    parse_error: str | None = None


@dataclass(frozen=True, slots=True)
class ScanResult:
    repository: str
    files_scanned: int
    python_files: int
    truncated: bool
    files: tuple[ScannedFile, ...]

    def to_dict(self) -> dict[str, object]:
        return {
            "repository": self.repository,
            "files_scanned": self.files_scanned,
            "python_files": self.python_files,
            "truncated": self.truncated,
            "files": [
                {
                    "path": item.path,
                    "size_bytes": item.size_bytes,
                    "symbols": [asdict(symbol) for symbol in item.symbols],
                    "imports": [asdict(reference) for reference in item.imports],
                    "parse_error": item.parse_error,
                }
                for item in self.files
            ],
        }


def resolve_workspace_path(workspace_root: Path, requested_path: str) -> Path:
    """Resolve a repository path while preventing traversal and symlink escapes."""
    if not requested_path.strip():
        raise ValueError("Repository path cannot be empty")
    root = workspace_root.expanduser().resolve(strict=True)
    candidate = Path(requested_path).expanduser()
    if not candidate.is_absolute():
        candidate = root / candidate
    try:
        resolved = candidate.resolve(strict=True)
        resolved.relative_to(root)
    except (ValueError, OSError) as exc:
        raise WorkspaceBoundaryError(
            "Repository path must exist and stay inside NEXUS_WORKSPACE_ROOT"
        ) from exc
    if not resolved.is_dir():
        raise ValueError("Repository path must point to a directory")
    return resolved


def _extract_python_metadata(
    source: str,
) -> tuple[tuple[PythonSymbol, ...], tuple[ImportReference, ...]]:
    tree = ast.parse(source)
    symbols: list[PythonSymbol] = []
    imports: list[ImportReference] = []

    def visit_body(body: list[ast.stmt], parent: str | None = None) -> None:
        for node in body:
            if isinstance(node, ast.ClassDef):
                symbols.append(
                    PythonSymbol(node.name, "class", node.lineno, node.end_lineno, parent)
                )
                visit_body(node.body, node.name)
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                symbols.append(
                    PythonSymbol(node.name, "function", node.lineno, node.end_lineno, parent)
                )
            elif isinstance(node, ast.Import):
                imports.extend(
                    ImportReference(alias.name, (alias.asname or alias.name,))
                    for alias in node.names
                )
            elif isinstance(node, ast.ImportFrom):
                imports.append(
                    ImportReference(
                        node.module,
                        tuple(alias.name for alias in node.names),
                        node.level,
                    )
                )

    visit_body(tree.body)
    return (
        tuple(sorted(symbols, key=lambda item: (item.line, item.name))),
        tuple(imports),
    )


class RepositoryScanner:
    def __init__(self, *, max_files: int = 20_000, max_file_bytes: int = 2_000_000) -> None:
        if max_files < 1 or max_file_bytes < 1:
            raise ValueError("Scan limits must be positive")
        self.max_files = max_files
        self.max_file_bytes = max_file_bytes

    def scan(self, repository: Path) -> ScanResult:
        """Scan metadata and Python syntax without importing or executing target code."""
        repository = repository.resolve(strict=True)
        if not repository.is_dir():
            raise ValueError("Repository path must point to a directory")

        scanned: list[ScannedFile] = []
        files_scanned = 0
        python_files = 0
        truncated = False

        for current_dir, dirnames, filenames in os.walk(repository, followlinks=False):
            dirnames[:] = sorted(
                name
                for name in dirnames
                if name not in IGNORED_DIRS
                and not (Path(current_dir) / name).is_symlink()
            )
            for filename in sorted(filenames):
                path = Path(current_dir) / filename
                if path.is_symlink() or not path.is_file():
                    continue
                if files_scanned >= self.max_files:
                    truncated = True
                    break
                files_scanned += 1
                if path.suffix != ".py":
                    continue

                python_files += 1
                relative_path = path.relative_to(repository).as_posix()
                size = 0
                try:
                    size = path.stat().st_size
                    if size > self.max_file_bytes:
                        scanned.append(
                            ScannedFile(
                                relative_path,
                                size,
                                (),
                                parse_error="File exceeds configured scan size limit",
                            )
                        )
                        continue
                    source = path.read_text(encoding="utf-8", errors="replace")
                    symbols, imports = _extract_python_metadata(source)
                    parse_error = None
                except (OSError, SyntaxError, UnicodeError) as exc:
                    try:
                        size = path.stat().st_size
                    except OSError:
                        size = 0
                    symbols, imports = (), ()
                    parse_error = f"{type(exc).__name__}: {exc}"
                scanned.append(
                    ScannedFile(relative_path, size, symbols, imports, parse_error)
                )
            if truncated:
                break

        return ScanResult(
            repository.name,
            files_scanned,
            python_files,
            truncated,
            tuple(scanned),
        )
