"""Versioned, local project configuration. Suggestions never become facts."""

from __future__ import annotations

import json
import math
import re
from functools import lru_cache
from importlib.resources import files
from pathlib import Path
from typing import Any

import yaml

CONFIG_FILENAME = "pipelineforge.yaml"
SCHEMA_VERSION = 1
PROFILES = (
    "personal-open-source", "startup", "small-business", "enterprise",
    "high-criticality", "custom",
)
_PROFILE_SUGGESTIONS: dict[str, dict[str, str]] = {
    "personal-open-source": {
        "criticality": "low",
        "guidance": "Keep contributor feedback fast while retaining essential security and quality checks.",
    },
    "startup": {
        "criticality": "medium",
        "guidance": "Prefer short feedback loops; confirm team, budget, provider, and infrastructure explicitly.",
    },
    "small-business": {
        "criticality": "medium",
        "guidance": "Compare operating effort with verified CI usage; keep required controls.",
    },
    "enterprise": {
        "criticality": "high",
        "guidance": "Document ownership, environments, and required controls before considering optimization.",
    },
    "high-criticality": {
        "criticality": "critical",
        "guidance": "Preserve required security controls; require explicit authorization for any pipeline change.",
    },
    "custom": {
        "criticality": "unspecified",
        "guidance": "Enter only values confirmed by the project owner.",
    },
}
_SECRET_VALUE = re.compile(
    r"(?i)(?:\bgh[pousr]_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b|"
    r"\bAKIA[A-Z0-9]{16}\b|-----BEGIN [A-Z ]*PRIVATE KEY-----|"
    r"\b(?:password|secret|token|credential)\s*[:=]\s*\S+)"
)


def empty_config(profile: str = "custom") -> dict[str, Any]:
    """Return a complete template; null means unknown, never numeric zero."""
    if profile not in PROFILES:
        raise ValueError(f"unknown profile {profile!r}; choose one of: {', '.join(PROFILES)}")
    return {
        "schema_version": SCHEMA_VERSION,
        "profile": profile,
        "project": {"identity": None, "stack": None},
        "team": {"size": None},
        "criticality": None,
        "budget": {"monthly_ci_cd": None, "currency": None},
        "cicd": {"provider": None, "runs_per_month": None, "deployments_per_month": None},
        "infrastructure": {"cloud_available": None, "self_hosted_available": None},
        "runners": {"managed": None, "self_hosted": None},
        "environments": None,
        "testing": {"strategies": None},
        "security": {"requirements": None},
        "optimization": {"policies": None},
        "authorization": {"constraints": None},
    }


def profile_suggestions(profile: str) -> dict[str, str]:
    if profile not in PROFILES:
        raise ValueError(f"unknown profile {profile!r}; choose one of: {', '.join(PROFILES)}")
    return dict(_PROFILE_SUGGESTIONS[profile])


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _exact_keys(obj: Any, required: set[str], path: str, errors: list[str]) -> bool:
    if not isinstance(obj, dict):
        errors.append(f"{path}: expected a mapping")
        return False
    missing = sorted(required - set(obj))
    unknown = sorted(set(obj) - required)
    if missing:
        errors.append(f"{path}: missing required keys: {', '.join(missing)}")
    if unknown:
        errors.append(f"{path}: unknown keys: {', '.join(unknown)}")
    return not missing and not unknown


def validate_config(value: Any) -> list[str]:
    """Validate v1 without accepting unknown keys, coercions, or secret-like values."""
    errors: list[str] = []
    try:
        schema = schema_document()
        if schema.get("properties", {}).get("schema_version", {}).get("const") != SCHEMA_VERSION:
            errors.append("bundled schema version does not match the supported runtime version")
    except RuntimeError as exc:
        errors.append(str(exc))
    top = {
        "schema_version", "profile", "project", "team", "criticality", "budget", "cicd",
        "infrastructure", "runners", "environments", "testing", "security", "optimization", "authorization",
    }
    if not _exact_keys(value, top, "$", errors):
        return errors
    if not isinstance(value["schema_version"], int) or isinstance(value["schema_version"], bool) or value["schema_version"] != SCHEMA_VERSION:
        errors.append("schema_version: expected integer 1")
    if value["profile"] not in PROFILES:
        errors.append(f"profile: expected one of {', '.join(PROFILES)}")
    groups = {
        "project": {"identity", "stack"}, "team": {"size"},
        "budget": {"monthly_ci_cd", "currency"},
        "cicd": {"provider", "runs_per_month", "deployments_per_month"},
        "infrastructure": {"cloud_available", "self_hosted_available"},
        "runners": {"managed", "self_hosted"}, "testing": {"strategies"},
        "security": {"requirements"}, "optimization": {"policies"},
        "authorization": {"constraints"},
    }
    for key, fields in groups.items():
        _exact_keys(value[key], fields, key, errors)
    if not isinstance(value["project"], dict) or not isinstance(value["team"], dict):
        return errors
    _nullable_string(value["project"].get("identity"), "project.identity", errors)
    _nullable_string_list(value["project"].get("stack"), "project.stack", errors)
    size = value["team"].get("size")
    if size is not None and (not isinstance(size, int) or isinstance(size, bool) or size < 0):
        errors.append("team.size: expected a non-negative integer or null")
    criticality = value.get("criticality")
    if criticality is not None and (not isinstance(criticality, str) or criticality not in {"low", "medium", "high", "critical"}):
        errors.append("criticality: expected low, medium, high, critical, or null")
    budget = value.get("budget") if isinstance(value.get("budget"), dict) else {}
    amount = budget.get("monthly_ci_cd")
    if amount is not None and (not _is_number(amount) or amount < 0):
        errors.append("budget.monthly_ci_cd: expected a finite non-negative number or null")
    currency = budget.get("currency")
    if currency is not None and (not isinstance(currency, str) or not re.fullmatch(r"[A-Z]{3}", currency)):
        errors.append("budget.currency: expected a three-letter uppercase currency code or null")
    cicd = value.get("cicd") if isinstance(value.get("cicd"), dict) else {}
    _nullable_string(cicd.get("provider"), "cicd.provider", errors)
    for key in ("runs_per_month", "deployments_per_month"):
        number = cicd.get(key)
        if number is not None and (not _is_number(number) or number < 0):
            errors.append(f"cicd.{key}: expected a finite non-negative number or null")
    infra = value.get("infrastructure") if isinstance(value.get("infrastructure"), dict) else {}
    for key in ("cloud_available", "self_hosted_available"):
        flag = infra.get(key)
        if flag is not None and not isinstance(flag, bool):
            errors.append(f"infrastructure.{key}: expected true, false, or null")
    runners = value.get("runners") if isinstance(value.get("runners"), dict) else {}
    for key in ("managed", "self_hosted"):
        _nullable_string_list(runners.get(key), f"runners.{key}", errors)
    _nullable_string_list(value.get("environments"), "environments", errors)
    for section, field in (("testing", "strategies"), ("security", "requirements"),
                           ("optimization", "policies"), ("authorization", "constraints")):
        block = value.get(section) if isinstance(value.get(section), dict) else {}
        _nullable_string_list(block.get(field), f"{section}.{field}", errors)
    stack = value.get("project", {}).get("stack") if isinstance(value.get("project"), dict) else None
    if isinstance(stack, list) and all(isinstance(item, str) for item in stack) and len(stack) != len(set(stack)):
        errors.append("project.stack: duplicate entries are not allowed")
    for path, text in _walk_strings(value):
        if _SECRET_VALUE.search(text):
            errors.append(f"{path}: secret-like value is not allowed; store no credentials or secrets")
    return errors


def _nullable_string(value: Any, path: str, errors: list[str]) -> None:
    if value is not None and (not isinstance(value, str) or not value.strip()):
        errors.append(f"{path}: expected a non-empty string or null")


def _nullable_string_list(value: Any, path: str, errors: list[str]) -> None:
    if value is None:
        return
    if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
        errors.append(f"{path}: expected a list of non-empty strings or null")


def _walk_strings(value: Any, path: str = "$"):
    yield from _walk_strings_seen(value, path, set())


def _walk_strings_seen(value: Any, path: str, seen: set[int]):
    if isinstance(value, dict):
        identity = id(value)
        if identity in seen:
            return
        seen.add(identity)
        for key, child in value.items():
            yield from _walk_strings_seen(child, f"{path}.{key}", seen)
    elif isinstance(value, list):
        identity = id(value)
        if identity in seen:
            return
        seen.add(identity)
        for index, child in enumerate(value):
            yield from _walk_strings_seen(child, f"{path}[{index}]", seen)
    elif isinstance(value, str):
        yield path, value


def load_config(path: Path) -> dict[str, Any]:
    path = Path(path).expanduser()
    if path.is_symlink():
        raise ValueError(f"refusing symlink configuration file: {path}")
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ValueError(f"cannot read configuration file {path}: {exc.strerror or exc.__class__.__name__}") from exc
    try:
        value = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        raise ValueError(f"{path}: invalid YAML: {exc.__class__.__name__}") from exc
    errors = validate_config(value)
    if errors:
        raise ValueError("invalid PipelineForge configuration:\n- " + "\n- ".join(errors))
    return value


def render_config(value: dict[str, Any]) -> str:
    errors = validate_config(value)
    if errors:
        raise ValueError("invalid PipelineForge configuration:\n- " + "\n- ".join(errors))
    return yaml.safe_dump(value, allow_unicode=True, sort_keys=False, default_flow_style=False)


def write_new_config(path: Path, value: dict[str, Any]) -> Path:
    path = Path(path).expanduser()
    if path.is_symlink():
        raise ValueError(f"refusing symlink configuration destination: {path}")
    errors = validate_config(value)
    if errors:
        raise ValueError("refusing to write invalid configuration:\n- " + "\n- ".join(errors))
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(render_config(value))
    except FileExistsError as exc:
        raise FileExistsError(f"configuration already exists; refusing to overwrite: {path}") from exc
    except OSError as exc:
        raise ValueError(f"cannot create configuration file {path}: {exc.strerror or exc.__class__.__name__}") from exc
    return path


def interactive_config(profile: str, input_fn=input, output_fn=print) -> dict[str, Any]:
    """Prompt for values; empty responses remain unknown and profile hints are advisory."""
    config = empty_config(profile)
    hint = profile_suggestions(profile)
    output_fn(f"Profile suggestion — criticality: {hint['criticality']}; {hint['guidance']}")
    config["project"]["identity"] = _ask_text("Project identity", input_fn)
    config["project"]["stack"] = _ask_list("Technology stack (comma-separated)", input_fn)
    config["team"]["size"] = _ask_int("Team size", input_fn)
    config["criticality"] = _ask_choice("Criticality (low/medium/high/critical)", {"low", "medium", "high", "critical"}, input_fn)
    config["budget"]["monthly_ci_cd"] = _ask_float("Monthly CI/CD budget (0 is explicit zero)", input_fn)
    config["budget"]["currency"] = _ask_text("Budget currency (ISO 4217, e.g. USD)", input_fn, upper=True)
    config["cicd"]["provider"] = _ask_text("CI/CD provider", input_fn)
    config["cicd"]["runs_per_month"] = _ask_float("Estimated CI runs per month", input_fn)
    config["cicd"]["deployments_per_month"] = _ask_float("Estimated deployments per month", input_fn)
    config["infrastructure"]["cloud_available"] = _ask_bool("Cloud infrastructure available? (y/n)", input_fn)
    config["infrastructure"]["self_hosted_available"] = _ask_bool("Self-hosted infrastructure available? (y/n)", input_fn)
    config["runners"]["managed"] = _ask_list("Managed runners (comma-separated)", input_fn)
    config["runners"]["self_hosted"] = _ask_list("Self-hosted runners (comma-separated)", input_fn)
    config["environments"] = _ask_list("Environments (comma-separated)", input_fn)
    config["testing"]["strategies"] = _ask_list("Testing strategies (comma-separated)", input_fn)
    config["security"]["requirements"] = _ask_list("Security requirements (comma-separated)", input_fn)
    config["optimization"]["policies"] = _ask_list("Optimization policies (comma-separated)", input_fn)
    config["authorization"]["constraints"] = _ask_list("Authorization constraints (comma-separated)", input_fn)
    return config


def _ask_text(label: str, input_fn, upper: bool = False) -> str | None:
    value = input_fn(f"{label} [Enter = unknown]: ").strip()
    return value.upper() if value and upper else (value or None)


def _ask_list(label: str, input_fn) -> list[str] | None:
    value = input_fn(f"{label} [Enter = unknown; [] = type none]: ").strip()
    if not value:
        return None
    if value == "[]":
        return []
    return [part.strip() for part in value.split(",") if part.strip()]


def _ask_int(label: str, input_fn) -> int | None:
    value = input_fn(f"{label} [Enter = unknown]: ").strip()
    if not value:
        return None
    try:
        result = int(value)
    except ValueError as exc:
        raise ValueError(f"{label}: enter a non-negative integer or leave blank") from exc
    if result < 0:
        raise ValueError(f"{label}: enter a non-negative integer or leave blank")
    return result


def _ask_float(label: str, input_fn) -> float | None:
    value = input_fn(f"{label} [Enter = unknown]: ").strip()
    if not value:
        return None
    try:
        result = float(value)
    except ValueError as exc:
        raise ValueError(f"{label}: enter a non-negative number or leave blank") from exc
    if not math.isfinite(result) or result < 0:
        raise ValueError(f"{label}: enter a finite non-negative number or leave blank")
    return result


def _ask_bool(label: str, input_fn) -> bool | None:
    value = input_fn(f"{label} [Enter = unknown]: ").strip().lower()
    if not value:
        return None
    if value in {"y", "yes", "s", "sí", "si"}:
        return True
    if value in {"n", "no"}:
        return False
    raise ValueError(f"{label}: enter y, n, or leave blank")


def _ask_choice(label: str, choices: set[str], input_fn) -> str | None:
    value = input_fn(f"{label} [Enter = unknown]: ").strip().lower()
    if not value:
        return None
    if value not in choices:
        raise ValueError(f"{label}: choose one of {', '.join(sorted(choices))}")
    return value


def effective_inputs(config: dict[str, Any], cli_values: dict[str, Any]) -> tuple[dict[str, Any], dict[str, str]]:
    """Resolve only supported engine inputs; suggestions remain advisory."""
    sources: dict[str, str] = {}
    paths = {
        "runs_per_month": ("cicd", "runs_per_month"),
        "criticality": ("criticality",),
    }
    values: dict[str, Any] = {}
    for name, path in paths.items():
        cli = cli_values.get(name)
        configured: Any = config
        for part in path:
            configured = configured.get(part) if isinstance(configured, dict) else None
        if cli is not None:
            values[name], sources[name] = cli, "cli"
        elif configured is not None:
            values[name], sources[name] = configured, "project_config"
        else:
            values[name], sources[name] = None, "unknown_or_engine_default"
    budget = config["budget"]["monthly_ci_cd"]
    currency = config["budget"]["currency"]
    cli_budget = cli_values.get("monthly_budget_usd")
    if cli_budget is not None:
        values["monthly_budget_usd"], sources["monthly_budget_usd"] = cli_budget, "cli"
    elif budget is not None and currency == "USD":
        values["monthly_budget_usd"], sources["monthly_budget_usd"] = budget, "project_config"
    elif budget is not None:
        values["monthly_budget_usd"], sources["monthly_budget_usd"] = None, "project_config_currency_unmapped"
    else:
        values["monthly_budget_usd"], sources["monthly_budget_usd"] = None, "unknown_or_engine_default"
    return values, sources


def suggestions_not_applied(profile: str) -> dict[str, str]:
    result = profile_suggestions(profile)
    result["applied"] = "false"
    return result


@lru_cache(maxsize=1)
def schema_document() -> dict[str, Any]:
    path = files("pipelineforge").joinpath("data/config/pipelineforge.schema.v1.json")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError("bundled PipelineForge v1 config schema is unavailable or invalid") from exc
