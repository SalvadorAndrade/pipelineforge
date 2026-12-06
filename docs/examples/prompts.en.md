# PipelineForge prompts

These prompts describe capabilities available in v0.1.0. PipelineForge does not run workflows or apply changes. Replace `LOCAL_PATH` with the project root and keep output paths outside that root.

## Audit a pipeline

> Analyze `LOCAL_PATH` with PipelineForge. Inspect GitHub Actions statically; do not run project code or workflows. For every finding, separate fact from inference and explain evidence, location, impact, confidence, trade-offs, and limitations. Write JSON and HTML outside the analyzed repository.

```sh
pipelineforge analyze LOCAL_PATH --json-out /tmp/pipelineforge-report.json --html-out /tmp/pipelineforge-dashboard.html
```

## Explore a budget

> Create a cost scenario for 120 runs per month, 8.4 minutes per job, 4 jobs per run, `ubuntu-latest`, and a USD 25 monthly budget. Label estimates, identify missing account inputs, and explain why the result is not an invoice.

```sh
pipelineforge analyze LOCAL_PATH --runs-per-month 120 --minutes-per-job 8.4 --jobs-per-run 4 --runner ubuntu-latest --visibility private --monthly-budget-usd 25 --json-out /tmp/pipelineforge-scenario.json
```

These are example assumptions, not observed metrics.

## Assess self-hosted runners

> Model self-hosted costs only from supplied inputs. Ask for monthly hardware, electricity, maintenance hours, and labor rate when missing; state availability, isolation, and incident exposure as limitations. Do not recommend persistent runners for untrusted code.

```sh
pipelineforge analyze LOCAL_PATH --monthly-hardware-usd 80 --electricity-kwh 45 --electricity-usd-per-kwh 0.18 --maintenance-hours 3 --self-hosted-hourly-rate-usd 40 --json-out /tmp/self-hosted.json
```

Example inputs; verify operator prices before use.

## Optimize test cadence

> Review static rules for events, filters, and concurrency. Separate what YAML proves from what needs run history. Do not remove security controls or move slower tests to a schedule without authorized usage metrics.

```sh
pipelineforge analyze LOCAL_PATH --json-out /tmp/test-cadence.json
```

## Compare cloud, self-hosted, and hybrid

> Compare strategies only with available inputs. Keep unknown quotas, wait time, storage, and operating costs as `unknown`. Explain isolation controls and workloads that are not eligible for self-hosted runners.

```sh
pipelineforge analyze LOCAL_PATH --runs-per-month 120 --minutes-per-job 8.4 --jobs-per-run 4 --runner ubuntu-latest --visibility private --json-out /tmp/strategies.json
```

## Prepare a workflow proposal

> Generate a reviewable YAML proposal for the repository. Do not apply it. Call out placeholders, runtime, and commands that need team confirmation, and review action SHAs before use.

```sh
pipelineforge propose LOCAL_PATH --output /tmp/ci-proposal.yml
```

## Design from scratch

> If the repository has too few signals to infer runtime and commands, do not invent an executable configuration. Explain what the owners must supply and limit PipelineForge to proposals it can derive from an existing repository.

v0.1.0 has no starter-project generator or empty-pipeline design command.
