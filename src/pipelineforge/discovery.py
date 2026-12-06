"""Read-only repository inventory and stack/test signals."""

from __future__ import annotations

import os
from pathlib import Path

SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "vendor", "dist", "build", "__pycache__"}
MAX_FILES = 20_000


def _files(root: Path) -> list[Path]:
    found: list[Path] = []
    for current, dirs, names in os.walk(root, followlinks=False):
        dirs[:] = [name for name in dirs if name not in SKIP_DIRS and not (Path(current) / name).is_symlink()]
        for name in names:
            path = Path(current) / name
            if path.is_symlink():
                continue
            found.append(path)
            if len(found) >= MAX_FILES:
                return found
    return found


def discover(root: Path) -> dict:
    root = root.resolve(strict=True)
    files = _files(root)
    names = {p.name.lower() for p in files}
    rel = [p.relative_to(root).as_posix() for p in files]
    stacks = []
    signals = {
        "python": {"pyproject.toml", "requirements.txt", "setup.py", "poetry.lock"},
        "node": {"package.json", "package-lock.json", "pnpm-lock.yaml", "yarn.lock"},
        "rust": {"cargo.toml"},
        "go": {"go.mod"},
        "java": {"pom.xml", "build.gradle", "build.gradle.kts"},
        "dotnet": {"*.csproj", "*.sln"},
        "ruby": {"gemfile"},
        "php": {"composer.json"},
    }
    for stack, markers in signals.items():
        if any(marker in names for marker in markers) or (
            stack == "dotnet" and any(p.lower().endswith((".csproj", ".sln")) for p in rel)
        ):
            stacks.append(stack)
    tests = [p for p in rel if Path(p).name.lower().startswith(("test_",)) or "/tests/" in f"/{p.lower()}/" or "/test/" in f"/{p.lower()}/" or Path(p).name.lower() in {"jest.config.js", "vitest.config.ts", "pytest.ini"}]
    workflows = sorted(p for p in rel if p.startswith(".github/workflows/") and Path(p).suffix.lower() in {".yml", ".yaml"})
    return {
        "root_name": root.name,
        "file_count": len(files),
        "file_limit_reached": len(files) >= MAX_FILES,
        "stacks": sorted(stacks),
        "test_signals": tests[:100],
        "has_tests": bool(tests),
        "workflows": workflows,
        "workflow_count": len(workflows),
    }
