"""Minimal CLI: analyze, propose, and verify, with no target-repository writes."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

from . import __version__
from .analysis import analyze
from .design import workflow_proposal
from .discovery import discover
from .management import doctor, install_skills, uninstall_cli, uninstall_skills, upgrade_verified_wheel
from .report import html_report, json_text


def _nonnegative(value: str) -> float:
    try:
        number = float(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must be a number") from exc
    if not math.isfinite(number) or number < 0:
        raise argparse.ArgumentTypeError("must be zero or greater")
    return number


def _output_path(raw: str, root: Path) -> Path:
    output = Path(raw).expanduser().resolve()
    if output == root or root in output.parents:
        raise ValueError("output must be outside the analyzed repository")
    output.parent.mkdir(parents=True, exist_ok=True)
    return output


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(prog="pipelineforge", description="Read-only CI/CD analysis and proposal generator")
    result.add_argument("--version", action="version", version=f"PipelineForge {__version__}")
    commands = result.add_subparsers(dest="command", required=True)
    a = commands.add_parser("analyze", help="discover, audit and compare cost scenarios locally")
    a.add_argument("repository", type=Path)
    a.add_argument("--json-out")
    a.add_argument("--html-out")
    a.add_argument("--runs-per-month", type=_nonnegative)
    a.add_argument("--minutes-per-job", type=_nonnegative)
    a.add_argument("--jobs-per-run", type=int, default=1)
    a.add_argument("--runner", choices=["ubuntu-latest", "ubuntu-24.04", "windows-latest", "windows-2025", "macos-latest", "macos-15"])
    a.add_argument("--visibility", choices=["public", "private"])
    a.add_argument("--included-usd", type=_nonnegative)
    a.add_argument("--monthly-budget-usd", type=_nonnegative)
    a.add_argument("--criticality", choices=["low", "medium", "high", "critical"])
    a.add_argument("--github-metrics", action="store_true", help="explicitly request a bounded read-only sample using authenticated GitHub CLI")
    a.add_argument("--github-repository", help="owner/name; otherwise infer from local origin only when --github-metrics is set")
    for name in ("monthly-hardware-usd", "electricity-kwh", "electricity-usd-per-kwh", "maintenance-hours", "self-hosted-hourly-rate-usd", "self-hosted-developer-wait-hours", "storage-gb-month", "storage-usd-per-gb-month", "developer-wait-hours", "developer-hourly-rate-usd"):
        a.add_argument(f"--{name}", type=_nonnegative)
    p = commands.add_parser("propose", help="write one reviewable workflow proposal outside the target repository")
    p.add_argument("repository", type=Path)
    p.add_argument("--output", required=True, help="proposal file path outside the analyzed repository")
    v = commands.add_parser("verify", help="check the shape and safe proposal-only policy of a report JSON")
    v.add_argument("report", type=Path)
    d = commands.add_parser("doctor", help="diagnose the local PipelineForge installation")
    d.add_argument("--json", action="store_true", help="emit machine-readable diagnostics")
    d.add_argument("--check-updates", action="store_true", help="report whether an update check is configured (no network request)")
    si = commands.add_parser("install-skill", help="install the canonical skill for a supported host")
    si.add_argument("--scope", choices=["user", "project"], default="user")
    si.add_argument("--agent", choices=["codex", "claude", "both"], default="both")
    si.add_argument("--root", type=Path, help="project root (required for project scope)")
    up = commands.add_parser("upgrade", help="install an explicitly verified local wheel with pipx")
    up.add_argument("--wheel", type=Path, required=True)
    up.add_argument("--sha256", required=True)
    un = commands.add_parser("uninstall", help="remove PipelineForge-managed components only")
    un.add_argument("--component", choices=["cli", "skills", "both"], default="both")
    un.add_argument("--scope", choices=["user", "project"], default="user")
    un.add_argument("--agent", choices=["codex", "claude", "both"], default="both")
    un.add_argument("--root", type=Path, help="project root when removing project-scoped skills")
    return result


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        if args.command == "analyze":
            if args.jobs_per_run < 1:
                raise ValueError("jobs-per-run must be at least 1")
            root = args.repository.resolve(strict=True)
            if not root.is_dir():
                raise ValueError("repository path must be a directory")
            own_names = ["monthly_hardware_usd", "electricity_kwh", "electricity_usd_per_kwh", "maintenance_hours"]
            own = {name: getattr(args, name) for name in own_names}
            own["hourly_rate_usd"] = args.self_hosted_hourly_rate_usd
            own["developer_wait_hours"] = args.self_hosted_developer_wait_hours
            report = analyze(root, runs_per_month=args.runs_per_month, minutes_per_job=args.minutes_per_job,
                             runner=args.runner, visibility=args.visibility, jobs_per_run=args.jobs_per_run,
                             included_usd=args.included_usd, storage_gb_month=args.storage_gb_month,
                             storage_usd_per_gb_month=args.storage_usd_per_gb_month,
                             developer_wait_hours=args.developer_wait_hours,
                             developer_hourly_rate_usd=args.developer_hourly_rate_usd,
                             criticality=args.criticality, monthly_budget_usd=args.monthly_budget_usd, own_costs=own,
                             use_github_metrics=args.github_metrics, repository=args.github_repository)
            serialized = json_text(report)
            if args.json_out:
                _output_path(args.json_out, root).write_text(serialized + "\n", encoding="utf-8")
            if args.html_out:
                _output_path(args.html_out, root).write_text(html_report(report), encoding="utf-8")
            if not args.json_out and not args.html_out:
                print(serialized)
            else:
                print(json.dumps({"status": "complete", "json": args.json_out, "html": args.html_out, "target_repository_modified": False}))
            return 0
        if args.command == "propose":
            root = args.repository.resolve(strict=True)
            if not root.is_dir():
                raise ValueError("repository path must be a directory")
            inventory = discover(root)
            proposal = workflow_proposal(inventory["stacks"], inventory["has_tests"])
            out = _output_path(args.output, root)
            out.write_text(proposal, encoding="utf-8")
            print(json.dumps({"status": "proposal_written", "output": str(out), "target_repository_modified": False}))
            return 0
        if args.command == "verify":
            report = json.loads(args.report.read_text(encoding="utf-8"))
            required = {"schema_version", "tool", "discovery", "workflows", "findings", "costs", "limitations", "write_policy"}
            missing = sorted(required - report.keys()) if isinstance(report, dict) else sorted(required)
            policy = report.get("write_policy") if isinstance(report, dict) else None
            safe = not missing and isinstance(policy, dict) and policy.get("target_repository_modified") is False
            result = {"status": "valid" if safe else "invalid", "missing_fields": missing,
                      "target_repository_modified": False if not missing else None}
            print(json.dumps(result, indent=2))
            return 0 if safe else 2
        if args.command == "doctor":
            return doctor(as_json=args.json, check_updates=args.check_updates)[0]
        if args.command == "install-skill":
            if args.scope == "project" and args.root is None:
                raise ValueError("--root is required with --scope project")
            result = install_skills(args.scope, ["codex", "claude"] if args.agent == "both" else [args.agent], args.root)
            print(json.dumps(result, indent=2, sort_keys=True))
            return 0
        if args.command == "upgrade":
            print(json.dumps(upgrade_verified_wheel(args.wheel, args.sha256), indent=2, sort_keys=True))
            return 0
        if args.command == "uninstall":
            if args.component in {"cli", "both"} and args.scope != "user":
                raise ValueError("the CLI is user-scoped; use --scope user when removing it")
            result = {}
            if args.component in {"skills", "both"}:
                if args.scope == "project" and args.root is None:
                    raise ValueError("--root is required with --scope project")
                result["skills"] = uninstall_skills(args.scope, ["codex", "claude"] if args.agent == "both" else [args.agent], args.root)
            if args.component in {"cli", "both"}:
                result["cli"] = uninstall_cli()
            print(json.dumps(result, indent=2, sort_keys=True))
            return 0
    except (OSError, ValueError, RuntimeError, json.JSONDecodeError) as exc:
        print(f"pipelineforge: {exc}", file=sys.stderr)
        return 2
    return 2
