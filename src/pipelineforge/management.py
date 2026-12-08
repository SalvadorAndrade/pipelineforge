"""Explicit, conservative installation helpers for PipelineForge skills."""

from __future__ import annotations

import hashlib
import importlib.metadata
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import zipfile
from pathlib import Path
from typing import Any

from .project_config import CONFIG_FILENAME, load_config

APP = "pipelineforge"
SKILL_RELATIVE = Path("skills") / APP / "SKILL.md"


def _user_config() -> Path:
    if os.name == "nt":
        return Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local")) / "PipelineForge"
    return Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / APP


def _manifest(scope: str, root: Path | None = None) -> Path:
    if scope == "user":
        return _user_config() / "managed-skills.json"
    if root is None:
        raise ValueError("project scope requires a project root")
    return root / ".pipelineforge-managed-skills.json"


def _skill_source() -> Path:
    candidates = [
        Path(sys.prefix) / "share" / APP / SKILL_RELATIVE,
        Path(__file__).resolve().parents[2] / SKILL_RELATIVE,
    ]
    for candidate in candidates:
        if candidate.is_file() and not candidate.is_symlink():
            return candidate.resolve()
    raise FileNotFoundError("canonical skill file is missing from this installation")


def _digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 128), b""):
            h.update(chunk)
    return h.hexdigest()


def _read_manifest(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"schema_version": 1, "managed_skills": {}}
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"refusing unsafe manifest path: {path}")
    if path.stat().st_size > 1024 * 1024:
        raise ValueError(f"manifest exceeds the 1 MiB safety limit: {path}")
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict) or value.get("schema_version") != 1 or not isinstance(value.get("managed_skills"), dict):
        raise ValueError(f"unsupported or malformed manifest: {path}")
    for key, record in value["managed_skills"].items():
        if (
            not isinstance(key, str)
            or not isinstance(record, dict)
            or record.get("host") not in {"codex", "claude"}
            or record.get("scope") not in {"user", "project"}
            or not isinstance(record.get("sha256"), str)
            or not re.fullmatch(r"[a-f0-9]{64}", record["sha256"])
        ):
            raise ValueError(f"malformed managed Skill entry: {path}")
    return value


def _write_manifest(path: Path, value: dict[str, Any]) -> None:
    boundary = Path.home() if path == _user_config() / "managed-skills.json" else path.parent
    _ensure_safe_dirs(path.parent, boundary)
    if path.is_symlink():
        raise ValueError(f"refusing symlink manifest path: {path}")
    fd, temp_name = tempfile.mkstemp(prefix=".pipelineforge-manifest-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(value, stream, indent=2, sort_keys=True)
            stream.write("\n")
        os.replace(temp_name, path)
    finally:
        Path(temp_name).unlink(missing_ok=True)


def _ensure_safe_dirs(path: Path, boundary: Path, *, create: bool = True) -> None:
    lexical_boundary = boundary.absolute()
    lexical_path = path.absolute()
    if lexical_boundary.is_symlink():
        raise ValueError(f"refusing symlink root: {lexical_boundary}")
    try:
        relative = lexical_path.relative_to(lexical_boundary)
    except ValueError:
        resolved_boundary = boundary.resolve()
        resolved_path = Path(os.path.realpath(path))
        try:
            relative = resolved_path.relative_to(resolved_boundary)
        except ValueError as exc:
            raise ValueError("skill destination escapes its allowed root") from exc
    boundary = boundary.resolve()
    if Path(os.path.realpath(path)) != boundary and boundary not in Path(os.path.realpath(path)).parents:
        raise ValueError("skill destination escapes its allowed root")
    current = boundary
    if current.exists() and (current.is_symlink() or not current.is_dir()):
        raise ValueError(f"unsafe directory: {current}")
    if create:
        current.mkdir(parents=True, exist_ok=True)
    for part in relative.parts:
        current = current / part
        if current.is_symlink() or (current.exists() and not current.is_dir()):
            raise ValueError(f"unsafe directory: {current}")
        if not current.exists():
            if not create:
                return
            current.mkdir()


def _destinations(scope: str, agents: list[str], root: Path | None) -> tuple[Path, dict[str, Path]]:
    if scope == "user":
        manifest = _manifest(scope)
        bases = {
            "codex": Path.home() / ".agents" / "skills",
            "claude": Path.home() / ".claude" / "skills",
        }
        boundaries = {"codex": Path.home(), "claude": Path.home()}
    elif scope == "project":
        if root is None:
            raise ValueError("project scope requires --root")
        root = root.resolve(strict=True)
        if not root.is_dir():
            raise ValueError("project root must be a directory")
        manifest = _manifest(scope, root)
        bases = {"codex": root / ".agents" / "skills", "claude": root / ".claude" / "skills"}
        boundaries = {"codex": root, "claude": root}
    else:
        raise ValueError("scope must be user or project")
    targets = {name: bases[name] / APP for name in agents}
    return manifest, targets


def install_skills(scope: str, agents: list[str], root: Path | None = None) -> dict[str, Any]:
    if not agents or any(agent not in {"codex", "claude"} for agent in agents):
        raise ValueError("select codex, claude, or both supported hosts")
    agents = list(dict.fromkeys(agents))
    manifest_path, targets = _destinations(scope, agents, root)
    manifest = _read_manifest(manifest_path)
    source = _skill_source()
    source_digest = _digest(source)
    updated = dict(manifest["managed_skills"])
    for agent, target_dir in targets.items():
        boundary = root if scope == "project" else Path.home()
        assert boundary is not None
        _ensure_safe_dirs(target_dir, boundary, create=False)
        target = target_dir / "SKILL.md"
        existing = updated.get(str(target))
        if target.is_symlink():
            raise ValueError(f"refusing symlink skill destination: {target}")
        if target.exists() and (
            not isinstance(existing, dict) or not target.is_file() or _digest(target) != existing.get("sha256")
        ):
            raise FileExistsError(f"skill already exists and is not an unchanged PipelineForge-managed file: {target}")
    installed: list[str] = []
    for agent, target_dir in targets.items():
        target = target_dir / "SKILL.md"
        key = str(target)
        existing = updated.get(key)
        if target.is_symlink():
            raise ValueError(f"refusing symlink skill destination: {target}")
        if target.exists():
            if not isinstance(existing, dict) or not target.is_file() or _digest(target) != existing.get("sha256"):
                raise FileExistsError(f"skill already exists and is not an unchanged PipelineForge-managed file: {target}")
            if _digest(target) == source_digest:
                installed.append(agent)
                continue
        boundary = root if scope == "project" else Path.home()
        assert boundary is not None
        _ensure_safe_dirs(target_dir, boundary)
        fd, temporary = tempfile.mkstemp(prefix=".pipelineforge-skill-", dir=target_dir)
        try:
            with os.fdopen(fd, "wb") as out, source.open("rb") as inp:
                shutil.copyfileobj(inp, out)
            os.chmod(temporary, 0o644)
            os.replace(temporary, target)
        finally:
            Path(temporary).unlink(missing_ok=True)
        updated[key] = {"host": agent, "sha256": source_digest, "source": "canonical-skill", "scope": scope}
        installed.append(agent)
    manifest["managed_skills"] = updated
    _write_manifest(manifest_path, manifest)
    return {"status": "installed", "scope": scope, "hosts": installed, "sha256": source_digest,
            "manifest": str(manifest_path), "paths": [str(p / "SKILL.md") for p in targets.values()]}


def uninstall_skills(scope: str, agents: list[str], root: Path | None = None) -> dict[str, Any]:
    if not agents:
        agents = ["codex", "claude"]
    if any(agent not in {"codex", "claude"} for agent in agents):
        raise ValueError("select codex, claude, or both supported hosts")
    manifest_path, targets = _destinations(scope, agents, root)
    manifest = _read_manifest(manifest_path)
    entries = dict(manifest["managed_skills"])
    removed: list[str] = []
    for agent, target_dir in targets.items():
        boundary = root if scope == "project" else Path.home()
        assert boundary is not None
        _ensure_safe_dirs(target_dir, boundary, create=False)
        target = target_dir / "SKILL.md"
        record = entries.get(str(target))
        if record is None or not target.exists():
            continue
        if target.is_symlink() or not target.is_file() or _digest(target) != record.get("sha256"):
            raise ValueError(f"managed skill changed since install; refusing to remove it: {target}")
        target.unlink()
        entries.pop(str(target), None)
        removed.append(str(target))
        try:
            target_dir.rmdir()
        except OSError:
            pass
    if entries:
        manifest["managed_skills"] = entries
        _write_manifest(manifest_path, manifest)
    else:
        manifest_path.unlink(missing_ok=True)
        try:
            manifest_path.parent.rmdir()
        except OSError:
            pass
    return {"status": "removed", "paths": removed, "manifest": str(manifest_path)}


def _dependency_detail() -> str:
    try:
        import yaml
        return f"PyYAML {yaml.__version__} importable"
    except ImportError:
        return "PyYAML unavailable"


def doctor(as_json: bool = False, check_updates: bool = False, config_file: Path | None = None) -> tuple[int, dict[str, Any]]:
    checks: list[dict[str, str]] = []

    def add(name: str, status: str, detail: str) -> None:
        checks.append({"check": name, "status": status, "detail": detail})

    add("python", "ok" if sys.version_info >= (3, 11) else "error", platform.python_version())
    try:
        version = importlib.metadata.version(APP)
        add("installed_version", "ok", version)
    except importlib.metadata.PackageNotFoundError:
        version = "unknown"
        add("installed_version", "warning", "distribution metadata not found")
    executable = shutil.which(APP)
    add("path", "ok" if executable else "warning", executable or "pipelineforge is not found on PATH")
    dependency = _dependency_detail()
    add("dependencies", "ok" if dependency != "PyYAML unavailable" else "error", dependency)
    add("installation_location", "ok", str(Path(__file__).resolve().parent))
    add("pipx", "ok" if shutil.which("pipx") else "info", shutil.which("pipx") or "pipx not installed")
    for host, base, binary in (
        ("codex", Path.home() / ".agents" / "skills" / APP, "codex"),
        ("claude", Path.home() / ".claude" / "skills" / APP, "claude"),
    ):
        host_cli = shutil.which(binary)
        add(f"host_{host}", "detected" if host_cli else "not_detected",
            host_cli or "host executable not detected; skill discovery not tested")
        skill = base / "SKILL.md"
        add(f"skill_{host}", "installed" if skill.is_file() else "not_installed", str(skill))
        writable = base.parent.exists() and os.access(base.parent, os.W_OK)
        add(f"permission_{host}", "ok" if writable else "needs_attention",
            "skill parent writable" if writable else "parent absent or not writable")
    manifest_path = _user_config() / "managed-skills.json"
    integrity = "ok"
    try:
        manifest = _read_manifest(manifest_path)
        allowed_user_skills = {
            str(Path.home() / ".agents" / "skills" / APP / "SKILL.md"),
            str(Path.home() / ".claude" / "skills" / APP / "SKILL.md"),
        }
        for raw, record in manifest["managed_skills"].items():
            target = Path(raw)
            if raw not in allowed_user_skills or target.is_symlink() or not target.is_file() or _digest(target) != record.get("sha256"):
                integrity = "error"
                break
    except (OSError, ValueError, json.JSONDecodeError):
        integrity = "error"
    add("managed_file_integrity", integrity, str(manifest_path))
    project_manifest = Path.cwd() / ".pipelineforge-managed-skills.json"
    if project_manifest.exists() or project_manifest.is_symlink():
        project_integrity = "ok"
        try:
            project_data = _read_manifest(project_manifest)
            project_root = Path.cwd().resolve()
            allowed_project_skills = {
                str(project_root / ".agents" / "skills" / APP / "SKILL.md"),
                str(project_root / ".claude" / "skills" / APP / "SKILL.md"),
            }
            for raw, record in project_data["managed_skills"].items():
                target = Path(raw)
                if raw not in allowed_project_skills or target.is_symlink() or not target.is_file() or _digest(target) != record.get("sha256"):
                    project_integrity = "error"
                    break
        except (OSError, ValueError, json.JSONDecodeError):
            project_integrity = "error"
        add("project_managed_file_integrity", project_integrity, str(project_manifest))
    project_config = Path(config_file).expanduser() if config_file is not None else Path.cwd() / CONFIG_FILENAME
    if config_file is not None or project_config.exists() or project_config.is_symlink():
        try:
            loaded = load_config(project_config)
            add("project_config", "ok", f"valid schema v{loaded['schema_version']}: {project_config}")
        except (OSError, ValueError) as exc:
            add("project_config", "error", str(exc))
    result: dict[str, Any] = {"tool": APP, "version": version,
                              "status": "ok" if not any(c["status"] == "error" for c in checks) else "needs_attention",
                              "checks": checks, "update_check": {"status": "not_requested"}}
    if check_updates:
        update = _latest_release(version)
        result["update_check"] = update
        add("update_check", update["status"], update.get("detail", update.get("latest_version", "")))
    if as_json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(f"PipelineForge doctor — {result['status']}")
        for item in checks:
            print(f"[{item['status']}] {item['check']}: {item['detail']}")
    return (0 if result["status"] == "ok" else 1), result


def upgrade_verified_wheel(wheel: Path, expected_sha256: str) -> dict[str, Any]:
    if wheel.is_symlink():
        raise ValueError("refusing a symlink wheel path")
    wheel = wheel.resolve(strict=True)
    if not wheel.is_file() or wheel.suffix != ".whl":
        raise ValueError("upgrade requires a regular local .whl file")
    if len(expected_sha256) != 64 or any(c not in "0123456789abcdefABCDEF" for c in expected_sha256):
        raise ValueError("--sha256 must be a 64-character hexadecimal digest")
    actual = _digest(wheel)
    if actual.lower() != expected_sha256.lower():
        raise ValueError("wheel SHA-256 does not match --sha256; installation was not changed")
    try:
        with zipfile.ZipFile(wheel) as archive:
            metadata_names = [name for name in archive.namelist() if name.endswith(".dist-info/METADATA")]
            if len(metadata_names) != 1:
                raise ValueError("wheel must contain exactly one distribution METADATA file")
            metadata = archive.read(metadata_names[0]).decode("utf-8", "replace")
    except (OSError, zipfile.BadZipFile) as exc:
        raise ValueError("invalid wheel archive") from exc
    package_name = next((line.partition(":")[2].strip().lower().replace("_", "-")
                         for line in metadata.splitlines() if line.lower().startswith("name:")), "")
    if package_name != APP:
        raise ValueError("verified wheel is not the PipelineForge distribution")
    pipx = _pipx_for_this_installation(require_transactional_upgrade=True)
    completed = subprocess.run([pipx, "install", "--force", str(wheel)], check=False, text=True, capture_output=True)
    if completed.returncode:
        raise RuntimeError("pipx upgrade failed; see pipx rollback/recovery guidance: " + completed.stderr.strip())
    return {"status": "upgraded", "wheel": str(wheel), "sha256": actual, "installer": "pipx"}


def uninstall_cli() -> dict[str, Any]:
    pipx = _pipx_for_this_installation()
    result = subprocess.run([pipx, "uninstall", APP], check=False, text=True, capture_output=True)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "pipx uninstall failed")
    return {"status": "removed", "component": "cli", "installer": "pipx"}


def _pipx_for_this_installation(*, require_transactional_upgrade: bool = False) -> str:
    pipx = shutil.which("pipx")
    if not pipx:
        raise RuntimeError("pipx is required to manage this CLI installation")
    if require_transactional_upgrade:
        version = subprocess.run([pipx, "--version"], check=False, text=True, capture_output=True)
        match = re.search(r"(?<![0-9])([0-9]+)\.([0-9]+)\.([0-9]+)", version.stdout)
        if version.returncode or not match or tuple(map(int, match.groups())) < (1, 19, 3):
            raise RuntimeError("transactional wheel upgrade requires pipx 1.19.3 or newer")
    home = subprocess.run([pipx, "environment", "--value", "PIPX_HOME"],
                          check=False, text=True, capture_output=True)
    if home.returncode:
        raise RuntimeError("could not determine the pipx environment directory")
    venv = (Path(home.stdout.strip()).expanduser() / "venvs" / APP).resolve()
    prefix = Path(sys.prefix).resolve()
    try:
        prefix.relative_to(venv)
    except ValueError as exc:
        raise RuntimeError("this CLI is not running from the pipx-managed PipelineForge environment") from exc
    return pipx


def _latest_release(installed: str) -> dict[str, str]:
    request = urllib.request.Request(
        "https://api.github.com/repos/SalvadorAndrade/pipelineforge/releases/latest",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "PipelineForge-doctor"},
    )
    try:
        with urllib.request.urlopen(request, timeout=4) as response:
            release = json.loads(response.read(1024 * 64).decode("utf-8"))
        latest = str(release.get("tag_name", ""))
        if not latest:
            return {"status": "unknown", "detail": "release response did not include a tag"}
        current_numbers = _version_numbers(installed)
        latest_numbers = _version_numbers(latest)
        if not current_numbers or not latest_numbers:
            return {"status": "unknown", "latest_version": latest, "detail": "version format could not be compared"}
        status = "update_available" if latest_numbers > current_numbers else "current"
        return {"status": status, "latest_version": latest}
    except (OSError, urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        return {"status": "unavailable", "detail": f"GitHub release check failed: {type(exc).__name__}"}


def _version_numbers(value: str) -> tuple[int, ...]:
    parts = value.lstrip("v").split(".")
    if len(parts) != 3 or any(not part.isdigit() for part in parts):
        return ()
    return tuple(int(part) for part in parts)
