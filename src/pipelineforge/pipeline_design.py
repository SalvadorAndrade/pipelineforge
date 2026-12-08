"""Deterministic, static CI/CD planning built from bounded repository evidence."""

from __future__ import annotations

from pathlib import Path

import yaml

from . import __version__
from .costs import hosted_cost, self_hosted_cost, strategy_comparison
from .design import workflow_proposal
from .discovery import discover
from .project_config import CONFIG_FILENAME, effective_inputs, load_config
from .safety import sanitize

_TESTS = (
    ("lint", "Static style feedback", "pull_request", "declared_linter", "medium", "Keeps style defects out of integration."),
    ("type_check", "Static type errors", "pull_request", "declared_type_tool", "medium", "Finds incompatible interfaces before merge."),
    ("unit", "Local behavior regression", "pull_request", "test_evidence", "high", "Fast feedback for isolated behavior."),
    ("integration", "Component boundary failures", "push_to_main", "multi_component_or_declared", "high", "Checks interactions at service boundaries."),
    ("end_to_end", "User-flow regression", "scheduled_or_release", "explicit_test_evidence", "medium", "Covers full flows when the project already supplies them."),
    ("contract", "Service/API mismatch", "pull_request", "declared_contract_suite", "medium", "Checks provider and consumer contracts when present."),
    ("smoke", "Deployment health", "after_deployment", "declared_environment", "high", "Confirms a deployed target only when one is explicitly configured."),
    ("regression", "Previously fixed defects", "pull_request", "test_evidence", "high", "Re-runs existing regression tests; no new command is inferred."),
    ("performance", "Latency/capacity regressions", "scheduled", "explicit_performance_suite", "medium", "Scheduled only where an existing suite and target are evidenced."),
    ("sast", "Source security defects", "pull_request", "explicit_sast_tool", "high", "Static security scanning where configured or confirmed."),
    ("dast", "Deployed application flaws", "staging", "verified_staging_target", "high", "Requires a verified isolated target; never guessed."),
    ("dependency_scan", "Known dependency vulnerabilities", "pull_request_and_schedule", "manifest_evidence", "high", "Useful where dependency manifests are discovered."),
    ("secret_scan", "Accidental credential commits", "pull_request", "always_recommended", "high", "Protects source history; do not print credential values."),
    ("container_scan", "Image package/config risks", "pull_request", "container_evidence", "medium", "Applicable only when a container build is evidenced."),
)

_EVENTS = ["pull_request", "push", "merge_to_main", "staging", "production", "release", "scheduled"]


def _available(test_id: str, inventory: dict, config: dict | None) -> tuple[bool, str]:
    if test_id == "lint":
        return bool(inventory["linters"]), "detected_linter" if inventory["linters"] else "no_linter_evidence"
    if test_id == "unit" or test_id == "regression":
        return inventory["has_tests"], "test_paths_detected" if inventory["has_tests"] else "no_test_paths_detected"
    if test_id == "type_check":
        enabled = bool(config and config["testing"]["strategies"] and test_id in config["testing"]["strategies"])
        return enabled, "explicit_config" if enabled else "not_declared"
    if test_id in {"integration", "contract"}:
        return bool(config and config["testing"]["strategies"] and test_id in config["testing"]["strategies"]), "explicit_config" if config and config["testing"]["strategies"] else "not_declared"
    if test_id == "end_to_end":
        return bool(config and config["testing"]["strategies"] and test_id in config["testing"]["strategies"]), "explicit_config" if config and config["testing"]["strategies"] else "not_declared"
    if test_id == "smoke":
        envs = config.get("environments") if config else None
        return bool(envs and any(x.lower() in {"staging", "production"} for x in envs)), "environment_declared" if envs else "no_environment_declared"
    if test_id in {"performance", "sast", "dast", "container_scan"}:
        return False, "tool_or_target_not_evidenced"
    if test_id == "dependency_scan":
        has_manifests = bool(inventory["components"] or inventory["package_managers"])
        return has_manifests, "dependency_manifest_detected" if has_manifests else "no_dependency_manifest_detected"
    return True, "advisory_control"


def _job_graph(inventory: dict) -> list[dict]:
    return [
        {"id": "discover", "event": "all", "needs": [], "parallel_group": "static", "purpose": "read-only inventory; no repository code is run"},
        {"id": "quality", "event": "pull_request,push,merge_to_main", "needs": ["discover"], "parallel_group": "checks", "purpose": "only evidenced lint and test commands; none are invented"},
        {"id": "security", "event": "pull_request,push,merge_to_main", "needs": ["discover"], "parallel_group": "checks", "purpose": "secret and dependency controls; tool availability must be confirmed"},
        {"id": "build", "event": "push,merge_to_main", "needs": ["quality", "security"], "parallel_group": "delivery", "purpose": "build only when a verified build command is supplied"},
        {"id": "deploy_staging", "event": "staging", "needs": ["build"], "parallel_group": "environments", "purpose": "proposal only; destination, credentials and command required"},
        {"id": "deploy_production", "event": "production,release", "needs": ["deploy_staging"], "parallel_group": "environments", "purpose": "proposal only; approval, destination and rollback contract required"},
        {"id": "scheduled", "event": "scheduled", "needs": ["discover"], "parallel_group": "scheduled", "purpose": "dependency/security drift only when tool and schedule are confirmed"},
    ]


def _environment_plan(config: dict | None) -> list[dict]:
    declared = config.get("environments") if config else None
    result = []
    for env in ("Development", "Sandbox", "Testing", "Staging", "Production"):
        exists = bool(declared and env.lower() in {item.lower() for item in declared})
        result.append({"environment": env, "status": "declared" if exists else "unknown", "promotion": "promote the same immutable artifact" if exists else "not proposed", "approval": "required before production" if env == "Production" else "owner-defined", "credentials": "separate environment-scoped credentials; never place values in reports", "migration": "explicit reversible migration contract required", "rollback": "verified rollback procedure required", "smoke_test": "after deployment only with verified target", "executable_deployment": False})
    return result


def design_pipeline(root: Path, *, strategy: str | None = None, config_path: Path | None = None,
                    runs_per_month: float | None = None, minutes_per_job: float | None = None,
                    runner: str | None = None, visibility: str | None = None,
                    jobs_per_run: int = 1, included_usd: float | None = None,
                    monthly_budget_usd: float | None = None, criticality: str | None = None,
                    storage_gb_month: float | None = None, storage_usd_per_gb_month: float | None = None,
                    developer_wait_hours: float | None = None, developer_hourly_rate_usd: float | None = None,
                    own_costs: dict | None = None) -> dict:
    """Return a reproducible plan; never execute or modify the inspected repository."""
    if strategy not in {None, "economy", "balanced", "high-assurance"}:
        raise ValueError("strategy must be economy, balanced, or high-assurance")
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("repository path must be a directory")
    inventory = discover(root)
    config_file = config_path or root / CONFIG_FILENAME
    config = load_config(config_file) if config_path is not None or config_file.exists() or config_file.is_symlink() else None
    values = {"runs_per_month": runs_per_month, "criticality": criticality, "monthly_budget_usd": monthly_budget_usd}
    sources = {k: "cli" if v is not None else "unknown" for k, v in values.items()}
    if config:
        values, sources = effective_inputs(config, values)
        declared = {
            "stack": config["project"]["stack"],
            "provider": config["cicd"]["provider"],
            "environments": config["environments"],
            "testing_strategies": config["testing"]["strategies"],
            "security_requirements": config["security"]["requirements"],
            "constraints": config["authorization"]["constraints"],
            "infrastructure_availability": config["infrastructure"],
        }
        inventory["deployment_environments"] = {"status": "declared" if config["environments"] is not None else "unknown", "values": config["environments"] or []}
        inventory["evidence_classification"] = {
            "detected": inventory["evidence_findings"],
            "declared": {key: value for key, value in declared.items() if value is not None},
            "inferred": [{"kind": "workspace", "evidence": inventory["workspace"]["evidence"], "status": inventory["workspace"]["status"]}] if inventory["workspace"]["status"].startswith("inferred") else [],
            "unknown": inventory["unknowns"],
        }
    else:
        inventory["evidence_classification"] = {"detected": inventory["evidence_findings"], "declared": {}, "inferred": [{"kind": "workspace", "evidence": inventory["workspace"]["evidence"], "status": inventory["workspace"]["status"]}] if inventory["workspace"]["status"].startswith("inferred") else [], "unknown": inventory["unknowns"]}
    testing = []
    for test_id, rationale, event, condition, risk, impact in _TESTS:
        available, evidence = _available(test_id, inventory, config)
        dependencies = {
            "lint": ["checkout"], "type_check": ["checkout", "verified_toolchain"], "unit": ["checkout", "verified_test_command"],
            "integration": ["build", "verified_service_dependencies"], "end_to_end": ["build", "verified_test_target"],
            "contract": ["build", "verified_contract_suite"], "smoke": ["deployment", "verified_target"],
            "regression": ["checkout", "existing_regression_tests"], "performance": ["scheduled_target", "verified_performance_suite"],
            "sast": ["checkout", "verified_sast_tool"], "dast": ["isolated_staging_target", "verified_dast_tool"],
            "dependency_scan": ["dependency_manifests"], "secret_scan": ["checkout", "verified_secret_scanner"],
            "container_scan": ["verified_container_build", "verified_scanner"],
        }
        testing.append({"id": test_id, "recommendation": "recommend" if available else "conditional_or_not_recommended_yet", "rationale": rationale, "event": event, "frequency": "per qualifying event; confirm repository policy", "dependencies": dependencies[test_id], "risk_mitigated": risk, "expected_impact": impact, "estimated_cost_usd": None, "mandatory_condition": condition, "evidence": evidence, "tool_or_command": "unknown" if not available else "must use an existing verified command/tool"})
    hosted = hosted_cost(values["runs_per_month"], minutes_per_job, runner, visibility, jobs_per_run, included_usd,
                         storage_gb_month, storage_usd_per_gb_month, developer_wait_hours, developer_hourly_rate_usd)
    own = self_hosted_cost(**(own_costs or {}))
    infrastructure = {
        "options": [
            {"type": "github_hosted", "status": "available_for_estimation" if hosted["status"] == "estimated" else "unknown_inputs", "capacity": "platform-managed; account quota and queue unknown", "isolation": "fresh managed runner per job; validate trust model", "availability": "platform-dependent", "maintenance": "lower operator maintenance", "concurrency": "quota/account dependent", "operating_cost_usd": hosted.get("estimated_full_monthly_total_usd"), "cost_status": hosted["status"], "architectures": ["x86-64", "ARM64 only when runner availability is confirmed"]},
            {"type": "self_hosted", "status": own["status"], "capacity": "unknown until capacity is declared", "isolation": "must be ephemeral or strongly isolated for untrusted code", "availability": "operator-owned and unknown", "maintenance": "operator-owned; costs not zero by default", "concurrency": "unknown until capacity is declared", "operating_cost_usd": own.get("estimated_monthly_usd"), "cost_status": own["status"], "architectures": ["x86-64", "ARM64 when hardware is verified"], "excluded_hosts": ["critical production servers"]},
            {"type": "hybrid", "status": "unknown", "capacity": "requires workload split and declared runner pools", "isolation": "hosted for untrusted work; isolated own runners only for eligible trusted workloads", "availability": "unknown", "maintenance": "mixed", "concurrency": "unknown", "operating_cost_usd": None, "cost_status": "unknown", "architectures": ["x86-64", "ARM64 when verified"]},
        ], "cost_comparison": strategy_comparison(hosted, own),
        "guardrails": ["Never route untrusted pull-request code to persistent privileged self-hosted runners.", "Do not use critical production servers as CI runners.", "Self-hosted does not mean zero cost."],
    }
    provider_is_gha_or_unspecified = not config or not config["cicd"]["provider"] or config["cicd"]["provider"] == "github-actions"
    proposed_yaml = workflow_proposal(inventory["stacks"], inventory["has_tests"]) if provider_is_gha_or_unspecified else None
    if proposed_yaml is None:
        yaml_status = "withheld_provider_not_supported_or_unknown"
    else:
        try:
            yaml.safe_load(proposed_yaml)
            yaml_status = "structurally_valid_conceptual_template"
        except yaml.YAMLError:
            yaml_status = "conceptual_template_syntax_unverified"
    strategies = []
    candidates = [strategy] if strategy else ["economy", "balanced", "high-assurance"]
    for name in candidates:
        if name == "economy":
            focus = "Avoid proven duplicate work; keep mandatory checks and isolate untrusted code."
            jobs = ["quality on pull_request", "security controls on pull_request", "build once after merge"]
        elif name == "balanced":
            focus = "Balance quick PR feedback with full integration and scheduled drift checks where tools exist."
            jobs = ["parallel evidenced PR checks", "build once and promote artifact", "scheduled dependency/security checks when configured"]
        else:
            focus = "Prioritize traceability, isolation, production approvals and deeper checks only with verified suites/targets."
            jobs = ["evidenced PR checks", "separate security checks", "staging smoke on verified target", "production approval and rollback contract"]
        estimate = hosted.get("estimated_full_monthly_total_usd")
        known_runner_cost = hosted.get("billable_after_included_usd")
        viable = "unknown" if monthly_budget_usd is None else ("no" if known_runner_cost is not None and known_runner_cost > monthly_budget_usd else ("yes" if estimate is not None and estimate <= monthly_budget_usd else "unknown"))
        strategies.append({"name": name, "architecture": focus, "jobs": jobs, "infrastructure": "hosted default; own/hybrid conditional on isolation and complete cost evidence", "test_matrix": [x["id"] for x in testing if x["recommendation"] == "recommend"], "cost": {"actual_usd": None, "estimated_usd": estimate, "simulated_usd": None, "unknown": estimate is None, "basis": "existing dated hosted-cost model; only supplied usage inputs"}, "budget_viability": viable, "risks": ["missing runtime, cost, usage or infrastructure inputs keep estimates unknown", "proposals do not prove operational behavior"], "tradeoffs": focus, "constraints": ["mandatory controls cannot be removed for cost", "no provider expansion", "no executable deployments without verified contracts"], "missing_inputs": hosted["missing_inputs"], "viable": viable != "no"})
    provider = config["cicd"]["provider"] if config else None
    return sanitize({
        "schema_version": "1.0", "tool": {"name": "PipelineForge", "mode": "static_design", "version": __version__},
        "target": {"name": inventory["root_name"]}, "design_strategy": strategy or "comparison", "provider": provider,
        "provider_support": "native_github_actions" if provider == "github-actions" else "unknown_or_configuration_only",
        "discovery": inventory, "events": _EVENTS, "jobs": _job_graph(inventory), "testing_strategy": testing,
        "infrastructure_advisor": infrastructure, "environment_strategy": _environment_plan(config),
        "security_controls": [
            {"control": "least_privilege", "recommendation": "grant only required repository/environment permissions; proposal defaults to contents: read", "required": True},
            {"control": "secret_protection", "recommendation": "never place secret values in reports or logs; use scoped secret stores", "required": True},
            {"control": "untrusted_code_isolation", "recommendation": "do not route untrusted pull request code to persistent privileged self-hosted runners", "required": True},
            {"control": "action_supply_chain", "recommendation": "keep Actions referenced by verified immutable commit SHA; re-verify before adopting", "required": True},
            {"control": "dependency_and_artifact_integrity", "recommendation": "scan declared dependencies where a verified tool exists and promote the same immutable artifact", "required": True},
            {"control": "environment_separation", "recommendation": "use separate environment-scoped credentials and access controls", "required": True},
            {"control": "production_approval", "recommendation": "require explicit production approval before deployment", "required": True},
            {"control": "artifact_protection", "recommendation": "limit artifact access and retention to an owner-confirmed policy", "required": True},
            {"control": "command_injection", "recommendation": "do not interpolate untrusted event input into shell; pass validated data as arguments", "required": True},
            {"control": "runner_safety", "recommendation": "never use critical production servers as runners; own runners require verified isolation and capacity", "required": True},
        ],
        "strategies": strategies, "costs": {"hosted": hosted, "self_hosted": own, "actual_usd": None, "estimated_usd": hosted.get("estimated_full_monthly_total_usd"), "simulated_usd": None, "status": "estimated" if hosted.get("estimated_full_monthly_total_usd") is not None else "unknown", "source": hosted.get("source")},
        "proposals": {"workflow_yaml": proposed_yaml, "yaml_status": yaml_status, "provider_assumption": "github-actions" if provider_is_gha_or_unspecified else None, "json": "this report", "html": "offline dashboard generated from this report", "executable_deployment": False},
        "assumptions": ["All repository data is untrusted input.", "No command, workflow, hook, build or test from the target was executed.", "No missing tool, command, destination, runtime, quota or cost was inferred as fact."],
        "missing_inputs": sorted(set(hosted["missing_inputs"] + own.get("missing_inputs", []) + ["verified build/install/test commands", "deployment destinations and contracts", "workflow history and runtime measurements", "runner capacity and isolation details"])),
        "implementation_plan": ["Confirm project-owned runtime and build/test commands.", "Review the event matrix and required checks.", "Verify runner isolation and complete cost inputs.", "Fill deployment contracts before considering executable deployment YAML."],
        "project_configuration": {"path": str(config_file) if config else None, "input_sources": sources, "compatibility": "supported S004 schema" if config else "no config; unknown fields remain unknown"},
        "write_policy": {"target_repository_modified": False, "target_code_executed": False, "outputs_default_outside_target": True},
    })
