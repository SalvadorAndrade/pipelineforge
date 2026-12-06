"""Bounded parsing for untrusted GitHub Actions YAML."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

MAX_WORKFLOW_BYTES = 1_000_000


class DuplicateKeyError(ValueError):
    pass


class StrictBaseLoader(yaml.BaseLoader):
    """Parse only basic YAML values; never construct Python-specific objects."""


def _construct_mapping(loader: StrictBaseLoader, node: yaml.nodes.MappingNode, deep: bool = False) -> dict[Any, Any]:
    result: dict[Any, Any] = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in result:
            raise DuplicateKeyError(f"duplicate mapping key at line {key_node.start_mark.line + 1}")
        result[key] = loader.construct_object(value_node, deep=deep)
    return result


StrictBaseLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,
    _construct_mapping,
)


def parse_workflow(path: Path) -> tuple[dict[str, Any] | None, str | None]:
    try:
        raw = path.read_bytes()
        if len(raw) > MAX_WORKFLOW_BYTES:
            return None, f"workflow exceeds {MAX_WORKFLOW_BYTES} byte limit"
        data = yaml.load(raw.decode("utf-8"), Loader=StrictBaseLoader)
        _check_structure(data)
    except (OSError, UnicodeDecodeError, yaml.YAMLError, ValueError) as exc:
        return None, f"invalid or unsupported YAML: {type(exc).__name__}"
    if not isinstance(data, dict):
        return None, "workflow root must be a mapping"
    return data, None


def _check_structure(value: Any, *, seen: set[int] | None = None, depth: int = 0, count: list[int] | None = None) -> None:
    seen = seen if seen is not None else set()
    count = count if count is not None else [0]
    if depth > 60:
        raise ValueError("YAML nesting exceeds limit")
    count[0] += 1
    if count[0] > 100_000:
        raise ValueError("YAML node count exceeds limit")
    if isinstance(value, (dict, list)):
        identity = id(value)
        if identity in seen:
            raise ValueError("recursive YAML aliases are unsupported")
        seen.add(identity)
        children = value.items() if isinstance(value, dict) else enumerate(value)
        for key, child in children:
            _check_structure(key, seen=seen, depth=depth + 1, count=count)
            _check_structure(child, seen=seen, depth=depth + 1, count=count)
        seen.remove(identity)


def workflow_line_map(path: Path) -> dict[str, int]:
    """Return workflow, job and step-key locations without constructing values."""
    try:
        node = yaml.compose(path.read_text(encoding="utf-8"), Loader=StrictBaseLoader)
    except (OSError, UnicodeDecodeError, yaml.YAMLError):
        return {}
    if not isinstance(node, yaml.nodes.MappingNode):
        return {}
    result = {
        str(key.value): key.start_mark.line + 1
        for key, _ in node.value
        if isinstance(key, yaml.nodes.ScalarNode)
    }
    for key, jobs_node in node.value:
        if not isinstance(key, yaml.nodes.ScalarNode) or key.value != "jobs" or not isinstance(jobs_node, yaml.nodes.MappingNode):
            continue
        for job_key, job_node in jobs_node.value:
            if not isinstance(job_key, yaml.nodes.ScalarNode):
                continue
            job_name = str(job_key.value)
            result[f"jobs.{job_name}"] = job_key.start_mark.line + 1
            if not isinstance(job_node, yaml.nodes.MappingNode):
                continue
            for property_key, property_node in job_node.value:
                if isinstance(property_key, yaml.nodes.ScalarNode) and property_key.value == "steps" and isinstance(property_node, yaml.nodes.SequenceNode):
                    for index, step_node in enumerate(property_node.value):
                        if not isinstance(step_node, yaml.nodes.MappingNode):
                            continue
                        for step_key, _ in step_node.value:
                            if isinstance(step_key, yaml.nodes.ScalarNode):
                                result[f"jobs.{job_name}.steps.{index}.{step_key.value}"] = step_key.start_mark.line + 1
    return result
