"""Deterministic GitHub Actions static rules."""

from __future__ import annotations

import hashlib
import itertools
import math
import re
from pathlib import Path
from typing import Any

from .yamlio import parse_workflow, workflow_line_map

UNTRUSTED = re.compile(r"\$\{\{\s*github\.event\.(?:issue\.title|issue\.body|pull_request\.title|pull_request\.body|comment\.body)\s*\}\}", re.I)
SHA_REF = re.compile(r"@(?:[0-9a-f]{40}|[0-9a-f]{64})$", re.I)


def _walk_strings(value: Any, path: str = ""):
    if isinstance(value, dict):
        for key, item in value.items():
            yield from _walk_strings(item, f"{path}.{key}" if path else str(key))
    elif isinstance(value, list):
        for i, item in enumerate(value):
            yield from _walk_strings(item, f"{path}[{i}]")
    elif isinstance(value, str):
        yield path, value


def _has_merge_key(value: Any) -> bool:
    if isinstance(value, dict):
        return "<<" in value or any(_has_merge_key(item) for item in value.values())
    if isinstance(value, list):
        return any(_has_merge_key(item) for item in value)
    return False


def _finding(path: str, rule: str, line: int | None, severity: str, confidence: str, kind: str,
             evidence: str, impact: str, recommendation: str, tradeoffs: str,
             rollback: str | None = None) -> dict:
    token = hashlib.sha256(f"{path}:{rule}:{evidence}".encode()).hexdigest()[:8]
    return {
        "id": f"PF-{rule.upper()}-{token}", "rule": rule, "kind": kind,
        "severity": severity, "confidence": confidence,
        "location": {"file": path, "line": line}, "evidence": evidence,
        "impact": impact, "recommendation": recommendation,
        "tradeoffs": tradeoffs, "rollback": rollback,
    }


def audit_workflows(root: Path, workflows: list[str], has_tests: bool) -> tuple[list[dict], list[dict]]:
    findings: list[dict] = []
    inventory: list[dict] = []
    for rel in workflows:
        file_path = root / rel
        data, error = parse_workflow(file_path)
        lines = workflow_line_map(file_path)
        if error:
            findings.append(_finding(rel, "yaml-invalid", None, "high", "high", "fact", error,
                "This workflow cannot be reliably inspected.", "Correct YAML and rerun the audit.", "A valid parser is required to avoid missed findings."))
            inventory.append({"path": rel, "status": "unparsed", "error": error})
            continue
        events = data.get("on", {})
        if isinstance(events, str):
            events = [events]
        if isinstance(events, dict):
            event_names = set(events)
        elif isinstance(events, list):
            event_names = set(events)
        else:
            event_names = {events} if events else set()
        jobs = data.get("jobs", {})
        jobs = jobs if isinstance(jobs, dict) else {}
        inventory.append({"path": rel, "status": "parsed", "events": sorted(map(str, event_names)), "job_count": len(jobs), "job_names": list(jobs)})

        def add(rule, line, severity, confidence, kind, evidence, impact, recommendation, tradeoffs):
            findings.append(_finding(rel, rule, line, severity, confidence, kind, evidence, impact, recommendation, tradeoffs))

        if _has_merge_key(data):
            add("yaml-merge-key", None, "medium", "high", "fact", "YAML merge key << is present; inherited values are not expanded by this parser.",
                "Static rules may miss effective workflow settings inherited from an anchor.",
                "Inline the workflow settings or review merged values manually before relying on this audit.",
                "Inlining may duplicate a small amount of YAML configuration.")

        if {"push", "pull_request"}.issubset(event_names):
            add("duplicate-trigger", lines.get("on"), "low", "medium", "inference",
                "Workflow subscribes to both push and pull_request.", "The same commit may run more than once depending on branch/event behavior.",
                "Check whether both events are needed; consider path/branch filters or a single source of truth.", "Removing an event can reduce feedback coverage.")
        if "concurrency" not in data:
            add("missing-concurrency", None, "medium", "high", "fact", "No top-level concurrency block is present.",
                "Superseded runs may consume runner time and delay useful feedback.",
                "Add a concurrency group keyed by workflow and ref, with cancel-in-progress for safe CI jobs.",
                "Do not cancel deployments or release jobs without checking their side effects.")

        all_strings = list(_walk_strings(data))
        has_cache = any("actions/cache" in value for _, value in all_strings)
        has_setup = False
        for job in jobs.values():
            for step in job.get("steps", []) if isinstance(job, dict) and isinstance(job.get("steps", []), list) else []:
                if not isinstance(step, dict):
                    continue
                uses = str(step.get("uses", ""))
                if any(name in uses for name in ("setup-node", "setup-python", "setup-java")):
                    has_setup = True
                    options = step.get("with", {})
                    if isinstance(options, dict) and options.get("cache"):
                        has_cache = True
        if not has_cache and has_setup:
            add("cache-absent", None, "low", "medium", "inference", "Language setup action is present and no cache configuration was found.",
                "Dependency downloads can repeat across runs.", "Evaluate the setup action's built-in cache or actions/cache with a lockfile key.",
                "Cache invalidation and platform-specific keys need maintenance.")

        matrix_jobs = []
        build_jobs, deploy_jobs = [], []
        workflow_has_tests = False
        for job_name, job in jobs.items():
            if not isinstance(job, dict):
                continue
            if "timeout-minutes" not in job:
                add("missing-timeout", lines.get(f"jobs.{job_name}"), "medium", "high", "fact", f"Job '{job_name}' has no timeout-minutes.",
                    "Hung jobs can consume capacity indefinitely within platform limits.", "Set a job-specific timeout based on observed duration.",
                    "Too-low limits can cancel legitimate slow runs.")
            strategy = job.get("strategy", {})
            matrix = strategy.get("matrix", {}) if isinstance(strategy, dict) else {}
            axes = [v for key, v in matrix.items() if key not in {"include", "exclude"} and isinstance(v, list)] if isinstance(matrix, dict) else []
            size = math.prod(max(1, len(v)) for v in axes) if axes else 0
            if size > 12:
                matrix_jobs.append((job_name, size))
            steps = job.get("steps", [])
            for step_index, step in enumerate(steps if isinstance(steps, list) else []):
                if not isinstance(step, dict):
                    continue
                uses = step.get("uses")
                step_text = f"{step.get('name', '')} {step.get('run', '')}".lower()
                if any(token in step_text for token in ("test", "pytest", "unittest", "cargo test", "go test")):
                    workflow_has_tests = True
                if isinstance(uses, str) and "@" in uses and not uses.startswith("./") and not SHA_REF.search(uses):
                    step_label = step.get("name") or f"step {step_index + 1}"
                    add("unpinned-action", lines.get(f"jobs.{job_name}.steps.{step_index}.uses"), "medium", "high", "fact", f"Action reference '{uses.split('@',1)[0]}' in job '{job_name}', {step_label}, is not pinned to a full commit SHA.",
                        "A movable tag can change code between runs.", "Pin third-party actions to a reviewed full commit SHA and update intentionally.",
                        "SHA pins need a maintenance process for security updates.")
                for key, value in _walk_strings(step.get("run", ""), f"jobs.{job_name}.steps.run"):
                    if UNTRUSTED.search(value):
                        add("untrusted-expression-shell", lines.get(f"jobs.{job_name}.steps.{step_index}.run"), "high", "medium", "inference",
                            "A run command interpolates pull request or issue text from github.event.",
                            "Untrusted event text may become shell syntax.", "Pass the value through an environment variable and quote it; avoid pull_request_target execution of fork code.",
                            "Changing the command interface may require script adjustments.")
            runner = job.get("runs-on", "")
            runner_text = " ".join(runner) if isinstance(runner, list) else str(runner)
            if "self-hosted" in runner_text.lower() and ("pull_request" in event_names or "pull_request_target" in event_names):
                add("self-hosted-untrusted-pr", lines.get(f"jobs.{job_name}"), "high", "medium", "inference",
                    f"Job '{job_name}' uses self-hosted runner on a workflow with pull request events.",
                    "Untrusted PR code may reach persistent infrastructure or secrets.",
                    "Use ephemeral isolated runners and restrict fork PRs; never expose privileged credentials to untrusted code.",
                    "Isolation increases setup and operating cost.")
            lname = job_name.lower()
            if "build" in lname or "package" in lname:
                build_jobs.append(job_name)
            if "deploy" in lname or "release" in lname:
                deploy_jobs.append(job_name)
        if matrix_jobs:
            add("matrix-large", lines.get(f"jobs.{matrix_jobs[0][0]}", lines.get("jobs")), "medium", "medium", "inference",
                "Matrix dimensions expand to more than 12 combinations: " + ", ".join(f"{name}={size}" for name,size in matrix_jobs),
                "Parallel jobs can multiply cost and queue use.", "Keep only supported version/platform combinations and use changed-path filtering where appropriate.",
                "Narrow matrices can reduce compatibility coverage.")
        if not has_tests:
            add("tests-not-detected", None, "info", "low", "inference", "No common test file/config signals were detected in the repository inventory.",
                "Required validation may be missing or use a non-standard location.", "Confirm the test command and add a required test job if appropriate.",
                "Static file-name detection can miss custom test layouts.")
        elif not workflow_has_tests:
            add("tests-not-in-workflow", lines.get("jobs"), "low", "low", "inference",
                "Repository test signals exist, but no job/step name or run command clearly invokes tests.",
                "The workflow may omit required test validation; custom scripts may not be recognized.",
                "Confirm the actual test command and make the required check visible in pull request feedback.",
                "Naming-based detection can miss wrapper scripts or custom commands.")
        elif "push" in event_names and any("test" in j.lower() for j in jobs):
            add("tests-frequent-event", lines.get("on"), "info", "low", "inference",
                "Tests run in a workflow subscribed to push; event frequency is not available from static YAML.",
                "Frequent events may increase total usage, but static evidence cannot prove waste.",
                "Use optional authorized run metrics before changing test frequency; keep fast critical checks on pull requests.",
                "Deferring tests can lengthen feedback or miss regressions.")
        if "pull_request_target" in event_names:
            add("pull-request-target", lines.get("on"), "high", "high", "fact",
                "Workflow subscribes to pull_request_target.", "This event runs with base-repository context and requires careful handling of untrusted PR content.",
                "Avoid checking out or executing fork code with privileged context; prefer pull_request where possible.",
                "Changing events can affect labeling/comment automation.")
        permissions = data.get("permissions")
        if permissions == "write-all":
            add("permissions-write-all", lines.get("permissions"), "high", "high", "fact", "Top-level permissions is write-all.",
                "Every supported token permission may be writable.", "Declare only required permissions, preferably read-only by default.",
                "Jobs that publish artifacts/releases may need narrow job-level write scopes.")
        elif isinstance(permissions, dict) and any(str(v).lower() == "write" for v in permissions.values()):
            add("permissions-write", lines.get("permissions"), "medium", "high", "fact", "One or more top-level token permissions are set to write.",
                "Excess permissions increase impact if a step is compromised.", "Move writes to the smallest job and permission set that needs them.",
                "Too-narrow scopes can break publishing steps.")
        elif permissions is None:
            add("permissions-implicit", None, "low", "low", "inference", "Workflow does not declare token permissions.",
                "Effective defaults depend on repository or organization policy.", "Set explicit least-privilege permissions after confirming required operations.",
                "A read-only declaration may require narrow write permissions for release jobs.")

        for _, value in all_strings:
            if "actions/upload-artifact" in value:
                artifact = next((step for job in jobs.values() if isinstance(job, dict) for step in job.get("steps", []) if isinstance(step, dict) and step.get("uses") == value), {})
                retention = artifact.get("with", {}).get("retention-days") if isinstance(artifact, dict) else None
                try:
                    days = int(retention)
                except (TypeError, ValueError):
                    days = None
                if days and days > 30:
                    add("artifact-retention", lines.get("jobs"), "low", "high", "fact", f"Artifact retention is {days} days.",
                        "Long retention can increase storage usage.", "Use the shortest period compatible with audit and recovery needs.",
                        "Short retention can remove artifacts needed for investigation.")
        if len(deploy_jobs) > 1:
            add("multiple-deploy-jobs", lines.get("jobs"), "medium", "low", "inference",
                "More than one job name resembles deploy/release: " + ", ".join(deploy_jobs),
                "Multiple deployment paths may duplicate delivery work.", "Confirm environments and conditions; consolidate only when they represent the same release path.",
                "Separate environments may intentionally need separate jobs.")
        if len(build_jobs) > 1:
            add("multiple-build-jobs", lines.get("jobs"), "low", "low", "inference",
                "More than one job name resembles build/package: " + ", ".join(build_jobs),
                "Build work may be repeated, but names alone do not establish duplication.",
                "Compare artifacts/needs and avoid rebuilding identical inputs where safe.",
                "Independent builds can improve isolation or target different platforms.")
        findings.sort(key=lambda row: ({"high": 0, "medium": 1, "low": 2, "info": 3}.get(row["severity"], 4), row["rule"], row["id"]))
    return findings, inventory
