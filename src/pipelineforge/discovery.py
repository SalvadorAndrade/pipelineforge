"""Read-only repository inventory and stack/test signals."""

from __future__ import annotations

import os
import json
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
    markers = {
        "package_managers": {"npm": {"package-lock.json"}, "pnpm": {"pnpm-lock.yaml"}, "yarn": {"yarn.lock"}, "poetry": {"poetry.lock"}, "uv": {"uv.lock"}, "pip": {"requirements.txt", "setup.py"}, "cargo": {"cargo.lock"}, "go": {"go.sum"}},
        "build_tools": {"docker": {"dockerfile"}, "docker_compose": {"docker-compose.yml", "docker-compose.yaml", "compose.yml", "compose.yaml"}},
        "linters": {"eslint": {".eslintrc", ".eslintrc.json", "eslint.config.js", "eslint.config.mjs"}, "ruff": {"ruff.toml", ".ruff.toml"}, "mypy": {"mypy.ini"}, "prettier": {".prettierrc", ".prettierrc.json"}},
    }
    detected = {group: sorted(name for name, candidates in items.items() if names.intersection(candidates)) for group, items in markers.items()}
    migrations = sorted(p for p in rel if any(part in {"migrations", "alembic"} for part in p.lower().split("/")) or "db/migrate" in p.lower())[:100]
    manifests = sorted(p for p in rel if Path(p).name.lower() in {"package.json", "pyproject.toml", "docker-compose.yml", "docker-compose.yaml", "compose.yml", "compose.yaml"})
    components = []
    for manifest in manifests[:100]:
        component = {"path": manifest, "kind": "application_or_service_candidate", "evidence": Path(manifest).name, "confidence": "medium"}
        if Path(manifest).name.lower() == "package.json":
            try:
                raw_manifest = (root / manifest).read_bytes()
                if len(raw_manifest) > 1_000_000:
                    raise ValueError("manifest exceeds size limit")
                package_data = json.loads(raw_manifest.decode("utf-8"))
                component["name"] = package_data.get("name") if isinstance(package_data.get("name"), str) else None
                component["declared_scripts"] = sorted(package_data.get("scripts", {}).keys()) if isinstance(package_data.get("scripts"), dict) else []
                dependencies = package_data.get("dependencies", {})
                dev_dependencies = package_data.get("devDependencies", {})
                component["declared_dependency_names"] = sorted({name for block in (dependencies, dev_dependencies) if isinstance(block, dict) for name in block if isinstance(name, str)})[:500]
            except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError):
                component["parse_status"] = "unreadable_or_invalid"
        components.append(component)
    workspace_files = sorted(p for p in rel if Path(p).name.lower() in {"pnpm-workspace.yaml", "lerna.json", "nx.json", "turbo.json"})
    workspace_detected = bool(workspace_files or len(components) > 1)
    frameworks = {
        "nextjs": sorted(p for p in rel if Path(p).name.lower().startswith("next.config.")),
        "vite": sorted(p for p in rel if Path(p).name.lower().startswith("vite.config.")),
        "angular": sorted(p for p in rel if Path(p).name.lower() == "angular.json"),
        "django": sorted(p for p in rel if Path(p).name.lower() == "manage.py"),
    }
    frameworks = {name: paths[:8] for name, paths in frameworks.items() if paths}
    evidence_findings = []
    for stack in sorted(stacks):
        evidence = sorted(p for p in rel if Path(p).name.lower() in signals.get(stack, set()))[:8]
        evidence_findings.append({"kind": "language_or_framework", "value": stack, "source": "repository_marker", "evidence": evidence, "confidence": "medium"})
    for group, values in detected.items():
        for value in values:
            evidence_findings.append({"kind": group, "value": value, "source": "repository_marker", "evidence": sorted(p for p in rel if Path(p).name.lower() in markers[group][value])[:8], "confidence": "high"})
    declared_commands = []
    for component in components:
        if component.get("declared_scripts"):
            declared_commands.extend({"component": component["path"], "script": name, "source": "package.json scripts", "status": "declared_not_executed"} for name in component["declared_scripts"])
    return {
        "root_name": root.name,
        "file_count": len(files),
        "file_limit_reached": len(files) >= MAX_FILES,
        "stacks": sorted(stacks),
        "test_signals": tests[:100],
        "has_tests": bool(tests),
        "workflows": workflows,
        "workflow_count": len(workflows),
        "evidence_findings": sorted(evidence_findings, key=lambda item: (item["kind"], item["value"])),
        "framework_evidence": [{"value": name, "source": "repository_marker", "evidence": paths, "confidence": "medium", "classification": "detected"} for name, paths in sorted(frameworks.items())],
        "package_managers": detected["package_managers"],
        "build_tools": detected["build_tools"],
        "linters": detected["linters"],
        "components": components,
        "workspace": {"detected": workspace_detected, "evidence": workspace_files or ([item["path"] for item in components] if len(components) > 1 else []), "status": "detected" if workspace_files else "inferred_from_multiple_manifests" if len(components) > 1 else "unknown"},
        "migration_paths": migrations,
        "declared_commands": sorted(declared_commands, key=lambda item: (item["component"], item["script"])),
        "deployment_environments": {"status": "declared_in_config_only", "values": []},
        "infrastructure_markers": sorted(p for p in rel if Path(p).suffix.lower() == ".tf" or Path(p).name.lower() in {"pulumi.yaml", "serverless.yml", "cloudformation.yaml", "template.yaml"}),
        "unknowns": ["runtime versions", "workflow execution history", "deployment destinations and commands unless declared in project config", "dependency graph beyond visible manifests"],
    }
