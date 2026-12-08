# Sprint 005 — Acceptance and evidence matrix

The complete approved scope and twelve criteria are in [the persisted specification](../planning/sprint-005-intelligent-cicd.md). Statuses below distinguish implementation from evidence; no acceptance decision is attributed to the Product Owner.

| Criterion | Required outcome | Implementation evidence | Validation evidence | Status |
|---|---|---|---|---|
| CA-S005-01 | Evidence-based static discovery, provenance/confidence, unknowns | `src/pipelineforge/discovery.py` | `test_discovery_evidence_and_read_only_node_fixture`, `test_multiservice_infrastructure_and_declared_environments_are_explicit` | Validated |
| CA-S005-02 | Deterministic pipeline design and event/job graph | `src/pipelineforge/pipeline_design.py` | `test_unknown_cost_is_not_zero_and_strategy_is_deterministic`, installed CLI smoke | Validated |
| CA-S005-03 | Proportional testing recommendations | `src/pipelineforge/pipeline_design.py` | Synthetic Node/Python/config cases in `tests/test_pipeline_design.py` | Validated |
| CA-S005-04 | Cloud, self-hosted and hybrid comparison with safety limits | `src/pipelineforge/pipeline_design.py`, `src/pipelineforge/costs.py` | `test_multiservice_infrastructure_and_declared_environments_are_explicit`, `test_budget_zero_and_high_assurance_do_not_remove_controls` | Validated |
| CA-S005-05 | Budget-aware estimated/unknown costs; no unknown-as-zero | `src/pipelineforge/costs.py`, `src/pipelineforge/pipeline_design.py` | `test_unknown_cost_is_not_zero_and_strategy_is_deterministic`, `test_budget_zero_and_high_assurance_do_not_remove_controls` | Validated |
| CA-S005-06 | Declared environment plans without executable deployments | `src/pipelineforge/pipeline_design.py` | `test_multiservice_infrastructure_and_declared_environments_are_explicit` | Validated |
| CA-S005-07 | Mandatory security guardrails | `src/pipelineforge/pipeline_design.py` | `test_budget_zero_and_high_assurance_do_not_remove_controls` | Validated |
| CA-S005-08 | Economy, Balanced, High Assurance trade-offs | `src/pipelineforge/pipeline_design.py` | Deterministic strategy and budget tests | Validated |
| CA-S005-09 | JSON, conceptual YAML, offline HTML | `src/pipelineforge/cli.py`, `src/pipelineforge/report.py` | CLI output test, HTML escaping test, installed wheel smoke | Validated |
| CA-S005-10 | Compatibility with S004 schema and no-config projects | `src/pipelineforge/pipeline_design.py` | `test_existing_config_and_cli_write_outputs_only_outside_target`, no-config tests | Validated |
| CA-S005-11 | Read-only; no target code execution | `src/pipelineforge/discovery.py`, `src/pipelineforge/pipeline_design.py` | Read-only fixture comparison, output-boundary tests | Validated |
| CA-S005-12 | Bilingual docs and reproducible examples | `README.md`, `README.en.md`, `docs/` | Local Markdown link check; packaged wheel check; paired Spanish/English guides | Validated |

## Validation boundary

Tests are synthetic and offline. 39 tests passed in Python 3.12; installed-wheel CLI smoke passed. They do not execute target repository scripts, GitHub Actions, deployments, or external services. Unknown costs, runtimes, commands, environments and permissions remain explicit. A conceptual YAML parse is not operational workflow validation. Technical validation is recorded; independent PO acceptance is not claimed.
