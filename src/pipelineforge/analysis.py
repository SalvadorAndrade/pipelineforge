"""High-level read-only analysis and optional, explicitly requested GitHub metrics."""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from . import __version__
from .audit import audit_workflows
from .costs import hosted_cost, load_pricing, self_hosted_cost, strategy_comparison
from .design import pipeline_guidance, remediation_plan, workflow_proposal
from .discovery import discover
from .safety import sanitize


def github_metrics(root: Path, repository: str | None) -> dict:
    if not repository:
        remote = subprocess.run(["git", "-C", str(root), "remote", "get-url", "origin"],
                                text=True, capture_output=True, timeout=5, check=False)
        url = remote.stdout.strip()
        match = re.search(r"github\.com[:/]([^/]+/[^/.]+)(?:\.git)?$", url)
        repository = match.group(1) if match else None
    if not repository or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository):
        return {"status": "unavailable", "reason": "A GitHub owner/repository was not identified."}
    try:
        response = subprocess.run(["gh", "api", f"repos/{repository}/actions/runs?per_page=100"],
                                  text=True, capture_output=True, timeout=10, check=False)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return {"status": "unavailable", "reason": "GitHub CLI unavailable or request timed out."}
    if response.returncode:
        return {"status": "unavailable", "reason": "GitHub CLI request failed; check operator authorization."}
    try:
        runs = json.loads(response.stdout).get("workflow_runs", [])
    except (json.JSONDecodeError, AttributeError):
        return {"status": "unavailable", "reason": "GitHub CLI returned an unreadable response."}
    durations = []
    by_workflow: dict[str, dict[str, float]] = {}
    for row in runs:
        try:
            from datetime import datetime
            start = datetime.fromisoformat(row["run_started_at"].replace("Z", "+00:00"))
            end = datetime.fromisoformat(row["updated_at"].replace("Z", "+00:00"))
            elapsed = max(0, (end - start).total_seconds() / 60)
            durations.append(elapsed)
            name = row.get("name") or "(unnamed workflow)"
            bucket = by_workflow.setdefault(name, {"run_count": 0, "elapsed_wall_minutes": 0.0})
            bucket["run_count"] += 1
            bucket["elapsed_wall_minutes"] += elapsed
        except (KeyError, ValueError, TypeError):
            continue
    return {"status": "observed_sample", "source": f"gh api repos/{repository}/actions/runs?per_page=100",
            "sample_count": len(runs), "durations_with_timestamps": len(durations),
            "mean_workflow_elapsed_minutes": round(sum(durations) / len(durations), 2) if durations else None,
            "workflow_distribution": [{"workflow": name, "run_count": int(values["run_count"]),
                                         "elapsed_wall_minutes": round(values["elapsed_wall_minutes"], 2)}
                                        for name, values in sorted(by_workflow.items())],
            "limit": "At most 100 most recent workflow runs; elapsed wall time is not billable job-minute usage and runner SKU is not established."}


def analyze(root: Path, *, runs_per_month: float | None = None, minutes_per_job: float | None = None,
            runner: str | None = None, visibility: str | None = None, jobs_per_run: int = 1,
            included_usd: float | None = None, storage_gb_month: float | None = None,
            storage_usd_per_gb_month: float | None = None,
            developer_wait_hours: float | None = None,
            developer_hourly_rate_usd: float | None = None,
            criticality: str | None = None, monthly_budget_usd: float | None = None,
            own_costs: dict | None = None,
            use_github_metrics: bool = False, repository: str | None = None,
            project_config: dict | None = None, config_input_sources: dict[str, str] | None = None) -> dict:
    root = root.resolve(strict=True)
    inventory = discover(root)
    findings, workflows = audit_workflows(root, inventory["workflows"], inventory["has_tests"])
    hosted = hosted_cost(runs_per_month, minutes_per_job, runner, visibility, jobs_per_run, included_usd,
                         storage_gb_month, storage_usd_per_gb_month,
                         developer_wait_hours, developer_hourly_rate_usd)
    own = self_hosted_cost(**(own_costs or {}))
    metrics = github_metrics(root, repository) if use_github_metrics else {"status": "not_requested"}
    proposed = workflow_proposal(inventory["stacks"], inventory["has_tests"])
    report = {
        "schema_version": "1.0",
        "tool": {"name": "PipelineForge", "version": __version__},
        "mode": "static_local_analysis",
        "target": {"name": inventory["root_name"]},
        "data_labels": {"findings": "static_evidence_and_inference", "usage": "unknown_unless_metrics_requested", "simulation": "not_actual_usage"},
        "discovery": inventory,
        "workflows": workflows,
        "findings": findings,
        "costs": {"hosted": hosted, "self_hosted": own, "strategies": strategy_comparison(hosted, own),
                  "pricing_snapshot": load_pricing()},
        "infrastructure_assessment": {
            "status": "operator_input_required" if own["status"] == "unknown" else "scenario_estimated",
            "inputs_required": own.get("missing_inputs", []),
            "security_note": "Do not route untrusted pull request code to persistent privileged runners; isolate and make ephemeral runners where possible."
        },
        "pipeline_design": pipeline_guidance(criticality, monthly_budget_usd, hosted, own),
        "quality_guidance": [
            "Keep deterministic lint, type and critical unit tests in pull request feedback.",
            "Use authorized run metrics before moving slower suites to a schedule; YAML alone cannot establish event frequency or wasted minutes.",
            "Preserve security checks and required validations when optimizing cost."
        ],
        "proposed_workflow_yaml": proposed,
        "remediation_plan": remediation_plan(findings),
        "metrics": metrics,
        "limitations": [
            "Static inspection does not execute workflows or prove runtime behavior.",
            "Missing account plan, included balance, storage and unobserved run history remain unknown.",
            "Self-hosted cost omits availability, security, replacement and incident exposure unless separately modeled.",
            "Rule findings are advisory; validate context before changing a pipeline."
        ],
        "write_policy": {"target_repository_modified": False, "implement_mode": "proposal_only"},
    }
    if project_config is not None:
        from .project_config import profile_suggestions
        provider = project_config["cicd"]["provider"]
        report["project_configuration"] = {
            "schema_version": project_config["schema_version"],
            "profile": project_config["profile"],
            "provider": provider,
            "provider_support": "native_github_actions" if provider == "github-actions" else (
                "configuration_only" if provider else "unknown"
            ),
            "declared": project_config,
            "profile_suggestions": profile_suggestions(project_config["profile"]),
            "profile_suggestions_applied": False,
            "input_sources": config_input_sources or {},
            "usage_label": "configured estimates are owner declarations, not observed usage",
        }
    return sanitize(report)
