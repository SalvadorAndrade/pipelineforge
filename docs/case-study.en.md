# Technical case study — PipelineForge

> **Evidence type:** product case study using a synthetic fixture. It does not describe a customer, use business data, or claim real monetary savings.

## Problem

Teams need to optimize pipelines without removing essential checks. Workflow names or YAML alone do not reveal billed job minutes, included quota, team wait cost, or the isolation quality of self-hosted runners. A recommendation that fills those gaps with zero can lead to an unsafe or incorrect decision.

## Motivation and scope

PipelineForge was designed as a local tool for reviewing GitHub Actions. The MVP does not operate infrastructure or edit repositories: it discovers signals, explains static rules, models costs with visible inputs, and produces artifacts for human review.

The included fixture contains two synthetic workflows, with deliberate cases for broad permissions, privileged events, and self-hosted runners on pull request events. It does not represent a real organization.

## Architecture decisions

- **Local modular monolith:** one Python package, one CLI, and one rules implementation keep operations simple.
- **Static analysis:** avoids executing untrusted code and enables deterministic review without a runner or external service.
- **JSON as the shared model:** drives the dashboard, local verification, and proposals without duplicating decisions.
- **Offline dashboard:** self-contained HTML/CSS/JavaScript; it does not send the report to an API or load external scripts.
- **Agent Skill as an interface:** Codex and Claude Code should invoke the same CLI; instructions do not reimplement rules.
- **Proposal, not automatic application:** teams can review runtime, permissions, commands, and reversibility before changing CI.

## Deterministic engine and costs

Rules report evidence, severity, confidence, impact, recommendation, and trade-offs. Costs use declared inputs and a dated snapshot; account billing is not inferred from YAML. Job minutes are rounded according to provider policy; missing private quota, storage, and usage remain unknown.

The budget interface is explicitly a simulation: it changes local values and does not write to the report or query billing. Self-hosted comparisons include hardware, electricity, and maintenance when provided; they do not reduce operating cost to zero just because GitHub runner minutes have no charge.

## Security and privacy

- The parser restricts YAML types and treats repository content as untrusted input.
- Access is confined to the local root; external symlinks are limited.
- The analyzer does not run workflows, scripts, tests, or shell from the analyzed repository.
- Output escapes HTML content and redacts secret-like strings.
- Artifacts are written outside the target repository.
- Rules are static advice; they do not guarantee runtime behavior.

## Agent integration

The canonical `skills/pipelineforge/SKILL.md` describes the safe workflow and boundaries; `pipelineforge` remains the only executable core. Format and host paths are documented for Codex and Claude Code. Empirical discovery in host-specific installations is not claimed.

## Spec-Driven Development

SpecForge Core v0.1.0 organizes requirements, specifications, criteria, tasks, evidence, reviews, and gates. CACCP keeps recoverable checkpoints and handoffs. The MVP's recorded technical validation includes the existing suite at 10/10 and local checks for installation, JSON, HTML, parser, and read-only behavior. This is project evidence, not a productivity benchmark.

Sprint closure governance is separate from publishing for review: G3 applies to sprint closure, requires evidence and independent review, and cannot be replaced by the implementer's self-assessment. A work branch and Draft PR provide review surfaces, not evidence of merge or release.

## Verified and unverified outcomes

**Verified in the project:** JSON reports and the dashboard come from the same analysis; the fixture contains two workflows; the CLI can generate, verify, and propose artifacts; recorded validation did not run Actions or modify the fixture.

**Not verified:** real savings, ROI, production lead-time improvement, empirical skill discovery in each host, total self-hosted infrastructure cost, or billing accuracy for a specific account. No savings percentages or business metrics are claimed.

## Trade-offs and lessons

Static inspection is safe and fast, but does not model every expression or all GitHub Actions semantics. A reproducible price snapshot improves transparency but ages and needs review. Self-hosted recommendations must prioritize isolation and threat modeling before cost. Automation is most useful when unknown inputs stay visible and the team retains the final decision.

## Limitations

GitHub Actions is the only native provider. Merge keys are detected but not expanded. Larger runners, quotas, and storage require additional data. YAML proposals need human selection of runtime and commands. This case study is not a customer reference or production result.
