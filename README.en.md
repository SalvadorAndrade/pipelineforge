**English** · [Español](README.md)

![PipelineForge — Build smarter pipelines. Spend less. Ship faster.](docs/assets/branding/banner.en.svg)

![Project facts](docs/assets/branding/badges.svg)

# PipelineForge

**Build smarter pipelines. Spend less. Ship faster.**

PipelineForge helps engineering teams understand CI/CD pipelines before changing infrastructure or removing controls. It locally inspects GitHub Actions, connects findings to evidence, estimates cost scenarios, and creates reviewable proposals.

It is designed for developers, software architects, DevOps Engineers, IT Managers, AI Engineers, and technical recruiters who need clear trade-offs across cost, security, and delivery speed.

> **Privacy and scope:** analysis is local, static, and read-only against the target repository. It does not run workflows, change target files, or apply proposals. Included examples are synthetic; costs are estimates or simulations, never invoices or observed savings.

Foundation v0.1.0 is published. Professional distribution is prepared in Sprint 003 under a limited governance exception; S001 and G3 keep their recorded state pending official fixes for DEF-001/DEF-002.

## Contents

[Problem](#the-problem) · [Demo](#demo) · [Workflow](#how-it-works) · [Install](#installation) · [CLI](#cli) · [Configuration](docs/configuration.en.md) · [Agents](#use-with-agents) · [Costs](#costs-and-strategies) · [Security](#security-and-privacy) · [Method](#spec-driven-development) · [Limits](#known-limitations)

## The problem

Slow or oversized pipelines consume runner minutes, engineering capacity, and developer wait time. Cutting costs blindly can remove necessary checks or expose untrusted code to persistent runners.

PipelineForge makes the trade-offs visible before action:

- Inventories local signals and GitHub Actions workflows without running them.
- Explains every finding with location, evidence, severity, confidence, impact, and trade-offs.
- Separates facts, inferences, recommendations, observed data, estimates, and simulations.
- Compares cloud, self-hosted, and hybrid runners without treating unknown inputs as zero.
- Produces JSON, an offline dashboard, and reviewable YAML proposals requiring human review.

### Architecture

![PipelineForge architecture](docs/assets/diagrams/architecture.svg)

## Demo

The dashboard is generated from the JSON report for the same analysis. Screenshots use the synthetic fixture included here; they are not customer data or real savings results.

![Dashboard executive summary](docs/assets/screenshots/01-executive-summary.png)

[Open the offline dashboard](examples/demo-dashboard.html) · [Synthetic report](examples/demo-report.json) · [Budget simulator GIF](docs/assets/demo/budget-simulator.gif)

More views: [costs](docs/assets/screenshots/02-cost-analysis.png) · [findings](docs/assets/screenshots/03-optimization-findings.png) · [security](docs/assets/screenshots/04-security-findings.png) · [simulator](docs/assets/screenshots/05-budget-simulator.png) · [strategies](docs/assets/screenshots/06-infrastructure-comparison.png) · [proposal](docs/assets/screenshots/07-pipeline-proposal.png) · [mobile](docs/assets/screenshots/08-mobile-dashboard.png).

## How it works

![Audit workflow](docs/assets/diagrams/audit-flow.svg)

1. **Discover:** identifies workflows, stack signals, and tests under the local root.
2. **Audit:** applies deterministic rules to GitHub Actions YAML, treating the input as untrusted.
3. **Cost:** calculates from declared inputs and a dated snapshot. Account usage, quotas, and missing costs remain unknown.
4. **Design:** creates recommendations and a reviewable proposal; it does not write to the inspected repository.
5. **Human review:** the team decides what to change and preserves critical checks.

![Read-only security boundary](docs/assets/diagrams/read-only-security.svg)

## Architecture

One local package, one rules implementation, and one CLI. The Agent Skill is an instruction interface to the CLI; it does not contain a second rules engine. Maintenance commands diagnose and manage only the PipelineForge installation.

- Python 3.11+ and `argparse` for the CLI.
- PyYAML 6.0.4 with a safe loader for YAML parsing.
- JSON as the shared output model.
- Native HTML, CSS, and JavaScript for the offline dashboard.
- No backend, database, required container, CDN, or permanent service.

See the [architecture diagram](docs/assets/diagrams/architecture.svg) and [architecture decisions](docs/architecture/overview.md).

## Installation

Install Python 3.11+ and pipx, then download or clone the PipelineForge checkout. The installer does not download remote scripts or request administrator privileges. Local use needs no account or permanent service.

~~~sh
./install.sh
pipelineforge --version
pipelineforge doctor
~~~

On Windows PowerShell:

~~~powershell
.\install.ps1
pipelineforge --version
pipelineforge doctor
~~~

By default, it installs the CLI with pipx and the canonical Skill for Codex and Claude Code at user scope. Use --scope project for a project-local Skill, --cli-only or --skill-only to choose components, and --agent codex|claude|both to select hosts. The --wheel FILE --sha256 DIGEST option accepts a local wheel only when its digest comes from a trusted source. See docs/installation.en.md.

## CLI

### Analyze and write reports outside the target

```sh
pipelineforge analyze /path/to/project \
  --json-out /tmp/pipelineforge-report.json \
  --html-out /tmp/pipelineforge-dashboard.html
```

### Model an explicit scenario

```sh
pipelineforge analyze /path/to/project \
  --runs-per-month 120 \
  --minutes-per-job 8.4 \
  --jobs-per-run 4 \
  --runner ubuntu-latest \
  --visibility private \
  --monthly-budget-usd 25 \
  --json-out /tmp/pipelineforge-scenario.json
```

These numbers are example inputs, not measurements from a real repository.

### Create and inspect a proposal

```sh
pipelineforge propose /path/to/project --output /tmp/ci-proposal.yml
pipelineforge verify /tmp/pipelineforge-report.json
pipelineforge --version
pipelineforge doctor
pipelineforge doctor --json
```

Initialize and validate optional persistent project configuration:

```sh
pipelineforge init --profile startup
pipelineforge config validate
pipelineforge config show
```

Profiles only offer suggestions; unknown values stay unknown. See the [configuration guide](docs/configuration.en.md) and [Spanish version](docs/configuration.md).

Proposals are never applied. Review runtimes, commands, and project policy before use.

### Discovery and CI/CD architecture design

```sh
pipelineforge discover /path/to/project --json-out /tmp/discovery.json
pipelineforge design /path/to/project --json-out /tmp/design.json --html-out /tmp/design.html
pipelineforge design /path/to/project --strategy economy
pipelineforge design /path/to/project --strategy balanced
pipelineforge design /path/to/project --strategy high-assurance
```

Design output distinguishes declared commands from executed commands (none are executed), unknown inputs from estimates, and conceptual proposals from production-ready workflows. Without `pipelineforge.yaml`, missing inputs stay unknown. Output files are written outside the inspected project.

See the [discovery and design guide](docs/pipeline-design.en.md), [testing strategies](docs/testing-strategies.en.md), and [infrastructure advisor](docs/infrastructure-advisor.en.md).

## Use with agents

The canonical content lives in skills/pipelineforge/SKILL.md. Both agents use the same installed CLI:

- **Codex:** ~/.agents/skills/pipelineforge/ for the user or .agents/skills/pipelineforge/ for a project.
- **Claude Code:** ~/.claude/skills/pipelineforge/ for the user or .claude/skills/pipelineforge/ for a project.

The installer records ownership and a digest so it updates or removes only unchanged managed files. A SKILL.md at a documented path does not prove the agent discovered or activated it. This delivery documents official locations and does not claim empirical discovery in untested hosts. See docs/agent-skills.en.md.

## Costs and strategies

The engine keeps observed, estimated, and simulated costs separate. Estimates need run volume, minutes per job, jobs per run, runner, visibility, included usage, and where relevant storage and engineering time. Missing values remain `unknown` or `null`.

![Infrastructure strategy comparison](docs/assets/diagrams/infrastructure-strategies.svg)

| Strategy | Benefit | Costs and risks to check |
|---|---|---|
| Cloud-hosted | Low operations burden; scales with demand | Quotas, queues, runner rates, and storage |
| Self-hosted | Control over capacity and environment | Hardware, electricity, maintenance, isolation, availability, and incidents |
| Hybrid | Routes workloads by trust and demand | Requires eligibility rules, secure capacity, and data to split costs |

Rates are dated snapshots; included usage depends on the account. No savings are promised. See [benchmark and sources](docs/research/benchmark-and-pricing.md) and the [runner rate snapshot](src/pipelineforge/data/pricing/github-actions-2026-12.json).

## Use cases

- Audit broad permissions, pull request events, and self-hosted runner jobs.
- Find redundant tests or missing filters through evidence-backed rules.
- Model budget scenarios without confusing simulation with observed usage.
- Compare hosted, self-hosted, and hybrid runners with explicit inputs.
- Prepare a CI proposal for engineering and security review.
- Present a reproducible audit as an architecture and DevOps case study.

See [ready-to-use prompts](docs/examples/prompts.en.md) and the [technical case study](docs/case-study.en.md).

## Security and privacy

- Target code, tests, shell commands, and workflows are not executed.
- Paths are confined to the root; the analyzer does not write there.
- Reports and proposals go to a separate output path.
- Dashboard content from the repository is escaped; it loads no external resources.
- GitHub metrics require `--github-metrics` and explicitly authorized `gh` access.
- Static inspection cannot prove runtime behavior or guarantee a pipeline is safe.

## Spec-Driven Development

The project uses SpecForge Core v0.1.0 and CACCP to link requirements, specifications, criteria, tasks, tests, evidence, reviews, and transitions. G0/G1 prepare scope; G2 governs specific activities; G3 evaluates closure. Readiness does not grant permission or replace human approval.

Implementation stayed within the approved MVP. Current gates and evidence are documented under [`docs/operations/`](docs/operations/), with sequencing in the [roadmap and scope](docs/planning/sprint-000.md). Sprint closure depends on current canonical evidence and reviews.

## Project status

| Delivery | Verified status |
|---|---|
| Foundation v0.1.0 | Published on [GitHub Releases](https://github.com/SalvadorAndrade/pipelineforge/releases/tag/v0.1.0). |
| S001 | Implementation and publication accepted under a limited exception; administrative reconciliation and G3 remain pending because of SpecForge DEF-001/DEF-002. |
| S003 · Professional Distribution | Work is on an independent branch under the Product Owner's exception; it is not registered as canonically active. Version 0.2.0.dev0 is unreleased work. |

S003 does not change the v0.1.0 tag, run Actions, or declare S001/G3 closed. See the [changelog](CHANGELOG.md), [Foundation release notes](docs/releases/v0.1.0.md), and [S003 plan](docs/planning/sprint-003-professional-distribution.md).

## Known limitations

- GitHub Actions is the only natively audited provider in v0.1.0.
- YAML merge keys are detected but not expanded; static analysis does not reproduce all GitHub semantics.
- Larger runner SKUs, account quotas, storage rates, usage history, and self-hosted operating costs need more sources or inputs.
- Self-hosted costs remain `unknown` without operational and isolation data.
- Proposals need human selection of the runtime and project-specific commands.
- Skill discovery depends on local host installation and has not been certified here.
- No quantified real-world savings or production results are included.

## Author

**Salvador Martínez Andrade** · Maginova Lab · GitHub [@SalvadorAndrade](https://github.com/SalvadorAndrade) · [LinkedIn](https://www.linkedin.com/in/salvador-martinez-andrade-473836145/)

PipelineForge presents a practical approach to software architecture, technology infrastructure, automation, AI integration, project management, and operational optimization. The [technical case study](docs/case-study.en.md) describes decisions and evidence without claiming unmeasured business outcomes.
See the [professional profile](docs/author-profile.md) for the project’s architecture, infrastructure, DevOps, FinOps, automation, AI Engineering, and Spec-Driven Development focus.

## License

MIT. See [`LICENSE`](LICENSE).
