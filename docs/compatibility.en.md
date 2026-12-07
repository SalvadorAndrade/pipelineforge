# Compatibility and troubleshooting

## Compatibility

| Surface | Status | Evidence and limit |
|---|---|---|
| Python CLI | Python 3.11+ required | Package metadata and console entry point are present; validate installers on each target OS. |
| macOS | Empirically validated on macOS arm64 | Isolated pipx 1.19.3: installation, upgrade from v0.1.0, Doctor, reinstall, wrong digest, uninstall, and foreign-file preservation; see `docs/operations/sprint-003-validation.json`. This does not generalize to every macOS version. |
| Linux | Experimental | No Linux distribution was empirically tested in this environment. |
| Windows PowerShell | Experimental | Installer is included, but neither PowerShell nor Windows was empirically available here. |
| Codex Skill | Paths validated; discovery pending | Copied into isolated HOME and project; Codex CLI 0.159.3 detected. No agent session was started, so live discovery/invocation is unverified. |
| Claude Code Skill | Paths validated; discovery pending | Copied into isolated HOME and project; Claude Code 2.1.312 detected. No agent session was started, so live discovery/invocation is unverified. |
| GitHub Actions | Foundation's only native analysis provider | Sprint 003 adds no providers and does not run Actions. |

Documented Skill paths:

- Codex: ~/.agents/skills/ for user scope and .agents/skills/ for project scope.
- Claude Code: ~/.claude/skills/ for user scope and .claude/skills/ for project scope.

## Common issues

**pipx is missing:** install it using the official pipx guide for your OS. PipelineForge does not invoke sudo or install pipx automatically.

**pipelineforge is not on PATH:** open a new terminal and check pipx ensurepath. PipelineForge does not edit shell profiles automatically.

**PyYAML is missing:** activate the correct environment or reinstall the package in that environment with pipx; for a project virtual environment, use its own pip.

**The Skill already exists:** the installer protects an untracked Skill. Review the destination and decide manually how to preserve it; do not delete it to bypass the ownership check.

**The digest differs:** stop and confirm the wheel and SHA-256 came from the same trusted release record. Do not install a wheel whose digest does not match.

**The upgrade cannot run:** updates require a verifiable local wheel. PipelineForge does not download code, publish to PyPI, or enable automatic upgrades.

**Doctor shows skill_installed but the host does not activate PipelineForge:** confirm the path, start a new session, and inspect the host's Skill inventory/selector. Do not claim empirical compatibility until observed there.

**Uninstall leaves a file:** the content changed after installation or no longer matches its manifest. It is preserved for safety; review it and remove it manually only if you confirm it is yours.

## Official documentation

- [Python Packaging User Guide: standalone CLI applications with pipx](https://packaging.python.org/en/latest/guides/installing-stand-alone-command-line-tools/)
- [pipx: manage installed apps](https://pipx.pypa.io/stable/how-to/manage-installed-apps.html)
- [Codex: Skill installation locations](https://developers.openai.com/api/reference/cli)
- [Claude Code: Skills and locations](https://code.claude.com/docs/en/skills)
