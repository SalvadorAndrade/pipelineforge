"""Small deterministic CI cost models; unknown inputs remain unknown."""

from __future__ import annotations

from decimal import Decimal, ROUND_CEILING
from pathlib import Path

import json

DATA_PATH = Path(__file__).resolve().parent / "data" / "pricing" / "github-actions-2026-12.json"


def load_pricing() -> dict:
    return json.loads(DATA_PATH.read_text(encoding="utf-8"))


def hosted_cost(runs_per_month: float | None, minutes_per_job: float | None,
                runner: str | None, repository_visibility: str | None,
                jobs_per_run: int = 1, included_usd: float | None = None,
                storage_gb_month: float | None = None,
                storage_usd_per_gb_month: float | None = None,
                developer_wait_hours: float | None = None,
                developer_hourly_rate_usd: float | None = None) -> dict:
    pricing = load_pricing()
    missing = []
    rate = gross = net = None
    billable_minutes = total_minutes = None
    public_standard = False
    if runs_per_month is None or minutes_per_job is None or runner is None:
        missing.extend(name for name, value in (("runs_per_month", runs_per_month), ("minutes_per_job", minutes_per_job), ("runner", runner)) if value is None)
    else:
        rate = pricing["hosted_standard_rates_usd_per_minute"].get(runner)
        if rate is None:
            missing.append(f"rate:{runner}")
        else:
            billable_minutes = int(Decimal(str(minutes_per_job)).quantize(Decimal("1"), rounding=ROUND_CEILING))
            total_minutes = billable_minutes * jobs_per_run * runs_per_month
            gross = round(total_minutes * rate, 6)
            public_standard = repository_visibility == "public"
            net = 0.0 if public_standard else (max(0.0, gross - included_usd) if included_usd is not None else None)
    storage = round(storage_gb_month * storage_usd_per_gb_month, 6) if storage_gb_month is not None and storage_usd_per_gb_month is not None else None
    wait = round(developer_wait_hours * developer_hourly_rate_usd, 2) if developer_wait_hours is not None and developer_hourly_rate_usd is not None else None
    full_total = round(net + storage + wait, 2) if net is not None and storage is not None and wait is not None else None
    for name, value in (("storage_gb_month", storage_gb_month), ("storage_usd_per_gb_month", storage_usd_per_gb_month), ("developer_wait_hours", developer_wait_hours), ("developer_hourly_rate_usd", developer_hourly_rate_usd)):
        if value is None:
            missing.append(name)
    return {
        "status": "estimated" if gross is not None else "unknown",
        "runner": runner,
        "rate_usd_per_minute": rate,
        "jobs_per_run": jobs_per_run,
        "runs_per_month": runs_per_month,
        "minutes_per_job_input": minutes_per_job,
        "billable_minutes_per_job": billable_minutes,
        "total_billable_minutes_estimated": total_minutes,
        "estimated_gross_usd": gross,
        "billable_after_included_usd": net,
        "included_usage_usd": included_usd,
        "storage_gb_month": storage_gb_month,
        "storage_rate_usd_per_gb_month": storage_usd_per_gb_month,
        "storage_estimated_usd": storage,
        "developer_wait_hours": developer_wait_hours,
        "developer_hourly_rate_usd": developer_hourly_rate_usd,
        "developer_wait_estimated_usd": wait,
        "estimated_full_monthly_total_usd": full_total,
        "missing_inputs": missing,
        "visibility_policy_applied": "public_standard_runner_free" if public_standard else "account_quota_unknown_or_supplied",
        "source": pricing["source"], "queried_at": pricing["queried_at"],
    }


def self_hosted_cost(monthly_hardware_usd: float | None = None, electricity_kwh: float | None = None,
                     electricity_usd_per_kwh: float | None = None, maintenance_hours: float | None = None,
                     hourly_rate_usd: float | None = None, developer_wait_hours: float | None = None) -> dict:
    needed = {"monthly_hardware_usd": monthly_hardware_usd,
              "electricity_kwh": electricity_kwh,
              "electricity_usd_per_kwh": electricity_usd_per_kwh,
              "maintenance_hours": maintenance_hours,
              "hourly_rate_usd": hourly_rate_usd}
    missing = [key for key, value in needed.items() if value is None]
    if missing:
        return {"status": "unknown", "estimated_monthly_usd": None, "missing_inputs": missing,
                "runner_minutes_github_charge_usd": 0.0,
                "note": "GitHub runner-minute charge is zero for self-hosted; operating cost is unknown until inputs are supplied."}
    electricity = electricity_kwh * electricity_usd_per_kwh
    maintenance = maintenance_hours * hourly_rate_usd
    wait = (developer_wait_hours * hourly_rate_usd) if developer_wait_hours is not None else None
    known = monthly_hardware_usd + electricity + maintenance
    return {"status": "estimated", "hardware_usd": monthly_hardware_usd,
            "electricity_usd": round(electricity, 2), "maintenance_usd": round(maintenance, 2),
            "developer_wait_usd": round(wait, 2) if wait is not None else None,
            "estimated_monthly_usd": round(known + (wait or 0), 2),
            "wait_cost_included": wait is not None, "runner_minutes_github_charge_usd": 0.0,
            "note": "Excludes unknown availability, security, replacement and incident costs."}


def strategy_comparison(cloud: dict, own: dict) -> list[dict]:
    return [
        {"strategy": "Cloud hosted", "cost_usd": cloud.get("billable_after_included_usd"), "status": cloud["status"],
         "tradeoffs": "Low operations burden; quota, queue and runner availability depend on account and platform."},
        {"strategy": "Self-hosted", "cost_usd": own.get("estimated_monthly_usd"), "status": own["status"],
         "tradeoffs": "Can offer local control; hardware, maintenance, isolation, availability and wait time must be counted."},
        {"strategy": "Hybrid", "cost_usd": None, "status": "unknown",
         "tradeoffs": "Use hosted for untrusted or bursty work and isolated own runners only for eligible workloads; split usage is not supplied."},
    ]
