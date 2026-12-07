"""Reviewable pipeline proposals; never applies changes to the inspected repo."""

from __future__ import annotations

# Exact commits behind official release tags checked on 2026-12-05.
CHECKOUT_SHA = "3d3c42e5aac5ba805825da76410c181273ba90b1"  # actions/checkout v7.0.1
SETUP_PYTHON_SHA = "6d4fd22b20465ccc0f7354476588e8df7c9ca0e0"  # actions/setup-python v7.1.0
SETUP_NODE_SHA = "8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce"  # actions/setup-node v7.2.0

def workflow_proposal(stacks: list[str], has_tests: bool) -> str:
    if "python" in stacks:
        setup = [f"uses: actions/setup-python@{SETUP_PYTHON_SHA}", "with:", "  python-version: REPLACE_WITH_REVIEWED_VERSION"]
    elif "node" in stacks:
        setup = [f"uses: actions/setup-node@{SETUP_NODE_SHA}", "with:", "  node-version: REPLACE_WITH_REVIEWED_VERSION"]
    else:
        setup = ["# Add the reviewed setup action and toolchain version for this repository."]
    lines = [
        "# PROPOSAL ONLY — official action SHAs checked 2026-12-05; verify runtime and commands before use.",
        "name: CI proposal", "on:", "  pull_request:", "  push:", "    branches: [main]",
        "permissions:", "  contents: read", "concurrency:",
        "  group: ci-${{ github.workflow }}-${{ github.ref }}", "  cancel-in-progress: true",
        "jobs:", "  test:", "    runs-on: ubuntu-latest", "    timeout-minutes: 15", "    steps:",
        f"      - uses: actions/checkout@{CHECKOUT_SHA}", "      - name: Set up toolchain",
    ]
    lines.extend([f"        {line}" if not line.startswith("  ") else f"          {line.strip()}" for line in setup])
    lines.extend(["      - name: Install dependencies", "        run: REPLACE_WITH_REVIEWED_INSTALL_COMMAND"])
    if has_tests:
        lines.extend(["      - name: Run tests", "        run: REPLACE_WITH_REVIEWED_TEST_COMMAND"])
    else:
        lines.append("      # Confirm the test command before enabling this proposal.")
    return "\n".join(lines) + "\n"


def remediation_plan(findings: list[dict]) -> list[dict]:
    order = {"high": 0, "medium": 1, "low": 2, "info": 3}
    return [{"step": i + 1, "finding_id": f["id"], "priority": f["severity"],
             "action": f["recommendation"], "tradeoffs": f["tradeoffs"]}
            for i, f in enumerate(sorted(findings, key=lambda x: (order.get(x["severity"], 4), x["rule"], x["id"]))) ]


def pipeline_guidance(criticality: str | None, monthly_budget_usd: float | None, hosted: dict, own: dict) -> dict:
    if criticality in {"high", "critical"}:
        recommendation = "Prioritize isolation, required checks, predictable feedback and deployment controls. Consider hybrid only after runner isolation and capacity are verified."
        rationale = "Criticality is operator-provided; no persistent self-hosted runner should receive untrusted pull request code."
    elif criticality in {"low", "medium"} and monthly_budget_usd is not None:
        recommendation = "Compare the declared monthly budget against complete hosted and self-hosted estimates; start with cache, concurrency and removal of proven duplicate work."
        rationale = "The budget and criticality are declared, but unknown quota, storage and wait costs can change the comparison."
    else:
        recommendation = "Criticality or budget is missing; keep the current workflow and gather only the inputs that change the choice."
        rationale = "Static YAML cannot establish a safe cheapest strategy or developer queue impact."
    return {"criticality": criticality or "unknown", "monthly_budget_usd": monthly_budget_usd,
            "recommendation": recommendation, "rationale": rationale,
            "inputs": {"hosted_cost_status": hosted.get("status"), "self_hosted_cost_status": own.get("status")}}
