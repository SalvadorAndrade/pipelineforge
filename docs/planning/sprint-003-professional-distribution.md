# Sprint 003 — Professional Distribution

**Delivery status:** implementation work authorized under the Product Owner's limited governance exception.

**Canonical SpecForge status:** not started; SpecForge v0.1.0 DEF-001/DEF-002 remain unresolved.

**Branch:** feature/sprint-003-professional-distribution

**Base:** Foundation v0.1.0, tag commit 0bb40a4b87197994167edad8c2000b6ca24ced7a
**Budget:** USD 0

## Governance exception

The Product Owner replied “sí autorizo” to the exact decision request: permit S003 implementation on an independent branch while leaving S001 and G3 unchanged, and without registering S003 as canonically active until SpecForge fixes DEF-001/DEF-002.

This authorization permits scoped implementation and a Draft PR for review. It does not create canonical sprint/task/transition records, accept criteria, alter G3, close S001, authorize merge or release, or modify SpecForge. Canonical reconciliation must be performed with an official corrected SpecForge version.

At preparation time the PipelineForge tree was clean on main at a472df73b5a1e3ba1809f9134ee75e359d39ca91; origin/main matched. The SpecForge v0.1.0 release was the only published release observed; its Sprint 008 PR #10 remained open and Draft. No official correction for DEF-001/002 was found.

## Objective and design

Make the published local Foundation package usable across repositories from a user-managed CLI and shared Codex/Claude Code Skill. Keep the existing package and analysis engine as the only implementation. Use pipx for isolated global CLI management and explicit, tracked Skill copies for user or project scope. All update operations require an explicit versioned wheel and a digest supplied from a trusted release record.

## Scope

- POSIX shell and Windows PowerShell installers/uninstallers.
- CLI diagnosis, explicit hash-checked wheel upgrade, and selective uninstall.
- Codex and Claude Code Skill install paths in user or current-project scope.
- Bilingual installation, skills, doctor, upgrade, uninstall, compatibility, and troubleshooting instructions.
- Focused tests for idempotence, ownership, symlink/path handling, CLI surfaces, and wheel verification.

No PyPI publication, Actions, releases, merge, automatic project-repository edits, telemetry, backend, new analysis provider, or S004 work.

## Acceptance criteria

| Criterion | Required evidence |
|---|---|
| CA-S003-01 | Reproducible install from checkout or a wheel with matching SHA-256; package includes its canonical Skill. |
| CA-S003-02 | Repeating the same install leaves managed content unchanged; foreign files are not replaced. |
| CA-S003-03 | User/project Skill destinations follow current host docs; empirical discovery is claimed only when tested in that host. |
| CA-S003-04 | Doctor reports Python, installed version, PATH, dependencies, location, host executables, Skill locations, permissions, and managed-file digest status; text/JSON are available. |
| CA-S003-05 | Upgrade is explicit, local-wheel-only, package-identity and SHA-256 checked, and delegated to pipx recovery behavior. |
| CA-S003-06 | Uninstall removes only unchanged files recorded in the ownership manifest and pipx-owned CLI. |
| CA-S003-07 | Foundation analyze/propose/verify entry points and existing rules remain compatible. |
| CA-S003-08 | Both READMEs and detailed guides give matching, real commands and limitations. |
| CA-S003-09 | Focused tests cover package integrity, modified-file preservation and symlink refusal. |
| CA-S003-10 | Installation from a separate project directory is exercised without changing analyzed project files. |

## Compatibility evidence limits

- Current host paths and Skill discovery guidance are based on official documentation.
- This environment can test macOS/POSIX behavior and may detect local host executables. It cannot assert Windows or Linux empirical compatibility without those systems.
- An executable host command or a file at the documented path does not prove that a running agent loaded or selected a Skill.
- The version update check is optional and performs one unauthenticated GitHub Releases API request; default Doctor is offline.
- The wheel upgrade requires a digest from a trusted release record; PipelineForge does not download installers or compute trust from a mutable version label.

## Gate handling

S001 remains administratively open and G3 remains BLOCKED in SpecForge v0.1.0. This branch records the limited exception and technical work only. No canonical state is inferred from this planning document. The eventual acceptance and reconciliation remain append-only work for an official DEF-001/DEF-002 correction.
