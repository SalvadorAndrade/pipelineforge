# PipelineForge

**Build smarter pipelines. Spend less. Ship faster.**

PipelineForge is an Agent Skill and local tool for discovering, auditing, designing, and optimizing CI/CD around budget, infrastructure, security, quality, and performance. The initial scope covers static GitHub Actions analysis and hosted or self-hosted runners.

The tool is read-only against analyzed repositories. It distinguishes evidence, inferences, recommendations, observed, estimated, and simulated data. v0.1.0 creates reviewable proposals but never applies them.

The project is intentionally public. The roadmap has three sprints: S000 Discovery & Architecture, S001 Functional MVP, and S002 Validation, Portfolio & Release. S001 is authorized in a separate branch; S002 is not started.

Author: Salvador Martínez Andrade · Maginova Lab · MIT · target v0.1.0

## Local quick start

Requires Python 3.11+. Install the pinned runtime dependency and analyze a local repository:

```sh
python -m pip install .
pipelineforge analyze /path/to/repository --json-out /path/outside/repository/report.json --html-out /path/outside/repository/report.html
```

Static analysis does not execute target code or write into the target repository. The HTML works offline. Metrics require the explicit `--github-metrics` flag and authorized `gh` access. To create a reviewable workflow draft, run `pipelineforge propose /path/to/repository --output /path/outside/repository/ci-proposal.yml`; it is never applied automatically.

The dated rate snapshot is [`github-actions-2026-12.json`](src/pipelineforge/data/pricing/github-actions-2026-12.json). It includes source and query date; it is not an account invoice, and account quotas/storage remain unknown.

See [Discovery and roadmap](docs/planning/sprint-000.md), [architecture](docs/architecture/overview.md), and [benchmark and sources](docs/research/benchmark-and-pricing.md).
