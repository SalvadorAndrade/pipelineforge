# Per-project configuration

PipelineForge can read `pipelineforge.yaml` to reuse context declared by the project owner. The file is validated locally; its contents are never executed, and analysis does not modify the inspected repository.

## Initialize

From the project directory:

```sh
pipelineforge init
pipelineforge init --profile startup
pipelineforge init --profile startup --non-interactive
```

The interactive assistant asks about project identity, stack, team, criticality, budget, CI/CD, infrastructure, runners, environments, tests, security, optimization, and authorization constraints. Enter keeps a value unknown. Non-interactive mode writes a complete template with unknown values. Creation fails if the file already exists or the destination is a symbolic link; existing configuration is never overwritten.

[`examples/pipelineforge.yaml`](../examples/pipelineforge.yaml) is a template; it does not assert real infrastructure or budget.

## Explicit values

- `null`: unknown or undeclared.
- `0`: a known numeric value of zero.
- `false`: an explicit negative answer.
- `[]`: a known empty list; `null` means the list is unknown.

Do not turn unknown data into zero. Do not store secrets, tokens, credentials, or executable instructions in this file.

## Profiles

`personal-open-source`, `startup`, `small-business`, `enterprise`, `high-criticality`, and `custom` display qualitative suggestions. A profile does not fill fields, determine budget or infrastructure, or enter reports or estimates as fact.

## Validate and inspect

```sh
pipelineforge config validate
pipelineforge config show
pipelineforge config show --json
pipelineforge doctor
pipelineforge doctor --config /path/to/project/pipelineforge.yaml
```

The versioned v1 JSON Schema ships at `pipelineforge/data/config/pipelineforge.schema.v1.json`. Semantic validation rejects unknown keys, invalid types, and strings that look like credentials. YAML uses `safe_load`; Python tags and executable constructs are rejected.

## Consumption and precedence

Commands discover the project file by default, or accept an explicit `--config` path:

```sh
pipelineforge analyze /path/to/project --config /path/to/project/pipelineforge.yaml
pipelineforge propose /path/to/project --output /tmp/ci-proposal.yml --config /path/to/project/pipelineforge.yaml
```

For engine inputs it supports, precedence is explicit CLI argument > non-null file value > existing engine default. `analyze` consumes monthly runs, criticality, and budget only when its currency is USD; another currency is retained as context and is not converted. `propose` may use declared stack and test strategies. `doctor` validates configuration. Other keys remain context and do not enable new providers or execution paths.

Projects without a config file retain existing behavior. Reports label the source of configured inputs. Declared values are not observed metrics. Reports and proposals are written outside the inspected repository; proposals require review and separately authorized manual application.
