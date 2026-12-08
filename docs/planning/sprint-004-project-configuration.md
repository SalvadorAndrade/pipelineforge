# Sprint 004 — Project Configuration

## Authorization and governance

The Product Owner authorized S004 planning and implementation on `feature/sprint-004-project-configuration` after the S003 squash merge. The authorization is recorded in `docs/operations/sprint-004-authorization.json` and the originating user instruction. Development is independent of SpecForge sprint transitions while DEF-001/DEF-002 remain unresolved. This plan does not close S003 canonically, change G3 or historical transitions, or authorize S005, a release, GitHub Actions, or expenses. S003 CA-S003-03 is still partial; stable v0.2.0 remains gated on live Codex and Claude Code Skill discovery/invocation.

## Goal and boundary

Add persistent, versioned, project-local configuration for the existing PipelineForge CLI. Keep one local modular application, preserve the read-only analysis/proposal boundary, and support projects that have no configuration. `pipelineforge init` may create a new `pipelineforge.yaml` only when the user explicitly invokes it; it never overwrites an existing file. `analyze` and `propose` remain read-only against the analyzed project.

No new CI/CD provider, cost model, backend, database, network service, secret store, advanced pipeline engine, deployment, or release is in scope.

## Configuration contract v1

The file uses YAML and `schema_version: 1`. Required domains are project identity/stack, team size, criticality, monthly CI/CD budget and currency, provider and execution/deployment frequency, cloud and self-hosted infrastructure, managed/self-hosted runners, environments, test strategies, security requirements, optimization policies, and authorization constraints.

`null` means unknown. Numeric zero means explicitly set to zero. For list fields, `null` means unknown and `[]` means explicitly none. Booleans preserve `false` as an explicit value. Credentials and secrets are never accepted or stored.

The versioned JSON Schema is bundled with the package. Runtime validation uses the existing PyYAML dependency and checks schema version, types, enums, unknown keys, ranges, and secret-like values; no schema-validation dependency is added. YAML is parsed with `safe_load`; tags or executable constructs are not evaluated.

## Profile behavior

Profiles are `personal-open-source`, `startup`, `small-business`, `enterprise`, `high-criticality`, and `custom`. They provide visible qualitative suggestions only. Selecting a profile does not set actual project values, imply an infrastructure asset, or fill a budget. The generated config retains unknown values as `null` until the user supplies a value. Suggestions do not enter estimates or reports as observed facts.

## Precedence

For inputs supported by the current engine: explicit CLI argument > explicit non-null project configuration > existing engine default. `null` stays unknown and never becomes zero. Profile suggestions are advisory and are not applied. Repository discovery remains the source for detected stack/test facts unless a non-null configuration explicitly supplies those fields. Unsupported configuration data is preserved and shown as context; it does not enable a new provider or execution path.

## CLI proposal

- `pipelineforge init [--profile PROFILE] [--non-interactive] [--output PATH]`
- `pipelineforge config validate [--file PATH]`
- `pipelineforge config show [--file PATH] [--json]`
- `pipelineforge analyze REPOSITORY [existing options] [--config PATH]`
- `pipelineforge propose REPOSITORY --output PATH [--config PATH]`
- `pipelineforge doctor [--config PATH]`

The default config path is `pipelineforge.yaml` in the initialized project, or in the analyzed repository for `analyze`/`propose`. `doctor` checks the current project only when its config exists. `init` fails closed if the target exists or is a symlink. Non-interactive initialization creates the complete unknown-valued template and records the selected profile; interactive prompts accept Enter as unknown and never silently accept profile suggestions.

## Implementation decisions

1. Add one `project_config` module for schema loading, parsing, validation, profile suggestions, deterministic input resolution, initialization, and display.
2. Use the package's existing PyYAML dependency; keep profiles as small static Python data and the versioned JSON Schema as package data.
3. Keep configuration merge and CLI precedence in the existing CLI/analysis call path; do not fork the audit/cost engine.
4. Use strict keys and actionable path-qualified validation messages. Preserve explicit `0`, `false`, `null`, and empty-list distinctions.
5. Make file creation exclusive and non-overwriting. Configuration commands never execute content and never request credentials.
6. Add configuration context to reports with source labels; only the allowed finite inputs may affect calculations. Do not claim configured frequency or spend as observed metrics.

## Acceptance criteria

CA-S004-01: Interactive initialization produces a reproducible valid file; blank answers remain unknown.

CA-S004-02: Non-interactive initialization works, refuses overwrite/symlink targets, and produces the same versioned shape.

CA-S004-03: A versioned schema validates structure and semantics, rejects unknown keys and unsafe values, and reports actionable errors.

CA-S004-04: Six profiles provide visible suggestions without converting them into project facts or numeric budgets.

CA-S004-05: CLI > explicit config > existing engine default precedence is deterministic; `null`, `0`, `false`, and `[]` remain distinct.

CA-S004-06: `analyze`, `propose`, and `doctor` consume configuration in the defined scope without duplicating the engine.

CA-S004-07: Existing files, symlinks, secrets, and unsafe config values are refused; no instructions are executed.

CA-S004-08: Projects without `pipelineforge.yaml` retain existing behavior.

CA-S004-09: Spanish and English docs explain the same schema, commands, precedence, profiles, and safety behavior.

CA-S004-10: An independent synthetic repository can initialize, validate, inspect, analyze, propose, and run Doctor while analysis/proposal leave its working tree unchanged.

## Validation and delivery

Use targeted unit and CLI tests for new config behavior, one existing-suite run after implementation, and isolated synthetic project smoke. Do not run Actions or repeat S003's distribution validation. Publish the S004 branch and a Draft PR only; do not merge, create a tag/release, or start S005. Budget remains USD 0.
