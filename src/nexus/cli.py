"""Command-line utilities for the local NEXUS workspace."""

from __future__ import annotations

import argparse
import json
import os
import platform
import sys
from collections.abc import Sequence
from pathlib import Path

from nexus.core.config import get_settings
from nexus.repository_engine.scanner import (
    RepositoryScanner,
    WorkspaceBoundaryError,
    resolve_workspace_path,
)


def _workspace_names(root: Path) -> list[str]:
    """Return visible directories inside the workspace, excluding symlinks."""
    return sorted(
        (
            entry.name
            for entry in root.iterdir()
            if not entry.name.startswith(".")
            and not entry.is_symlink()
            and entry.is_dir()
        ),
        key=str.casefold,
    )


def _print_json(payload: object) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2, default=str))


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="nexus",
        description="Ferramentas locais e somente leitura do NEXUS.",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("doctor", help="Verifica o ambiente local do NEXUS.")
    commands.add_parser("workspaces", help="Lista os projetos disponíveis para análise.")
    scan_parser = commands.add_parser(
        "scan",
        help="Analisa estaticamente um projeto do workspace.",
    )
    scan_parser.add_argument("path", help="Nome ou caminho relativo dentro do workspace.")
    args = parser.parse_args(argv)

    settings = get_settings()
    root = settings.workspace_root

    if args.command == "doctor":
        api_key = ""
        if settings.deepseek_api_key:
            api_key = settings.deepseek_api_key.get_secret_value().strip()
        checks = {
            "python_supported": (3, 12) <= sys.version_info[:2] < (3, 14),
            "workspace_exists": root.is_dir(),
            "workspace_writable": os.access(root, os.W_OK),
        }
        _print_json(
            {
                "service": "NEXUS",
                "python_version": platform.python_version(),
                "workspace": str(root),
                "checks": checks,
                "deepseek_api_key_configured": bool(api_key),
                "status": "ok" if all(checks.values()) else "attention_required",
            }
        )
        return 0 if all(checks.values()) else 1

    if args.command == "workspaces":
        try:
            _print_json({"workspace": str(root), "items": _workspace_names(root)})
        except OSError as exc:
            print(f"Não foi possível listar o workspace: {exc}", file=sys.stderr)
            return 1
        return 0

    if args.command == "scan":
        try:
            repository = resolve_workspace_path(root, args.path)
            result = RepositoryScanner(
                max_files=settings.max_scan_files,
                max_file_bytes=settings.max_file_bytes,
            ).scan(repository)
        except (WorkspaceBoundaryError, ValueError, OSError) as exc:
            print(f"Falha na análise: {exc}", file=sys.stderr)
            return 2
        _print_json(result.to_dict())
        return 0

    parser.error("Comando não reconhecido")
    return 2
