# Codex and Claude Code Skills

PipelineForge keeps one canonical source at skills/pipelineforge/SKILL.md. The package includes the same Skill as a data file so installers can find it from a wheel.

| Host | User | Project |
|---|---|---|
| Codex | ~/.agents/skills/pipelineforge/ | .agents/skills/pipelineforge/ |
| Claude Code | ~/.claude/skills/pipelineforge/ | .claude/skills/pipelineforge/ |

These paths follow each host's official documentation. Installing a Skill does not prove that an active session discovered or invoked it; starting a new session may be needed.

~~~sh
pipelineforge install-skill --scope user --agent both
pipelineforge install-skill --scope project --root /path/to/project --agent codex
~~~

The installer creates a manifest of owned paths and SHA-256 digests. If an existing Skill is not in that manifest or its content has changed, it is not replaced. To update, run install-skill again; only an owned copy whose digest still matches its record can be replaced. To remove:

~~~sh
pipelineforge uninstall --component skills --scope user --agent both
pipelineforge uninstall --component skills --scope project --root /path/to/project --agent codex
~~~

The Skill calls the installed CLI; it does not duplicate analysis rules. Analysis remains local and read-only. Installing the Skill does not authorize changes to an analyzed pipeline.

## Validation and limits

Codex and Claude Code behavior is documented from their official location guidance. Empirical discovery is claimed only after opening the host, starting a new session, and observing the Skill in its inventory. A host executable on PATH does not prove discovery.
