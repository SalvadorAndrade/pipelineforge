# Compatibility and troubleshooting

## Compatibility

| Surface | Status | Evidence and limit |
|---|---|---|
| Python CLI | Python 3.11+ required | Package metadata and console entry point are present; validate installers on each target OS. |
| macOS | POSIX installer available | Uses sh, pipx, and user paths; execution on this machine does not prove support for every macOS version. |
| Linux | POSIX design | No Linux distribution was empirically tested in this environment. |
| Windows PowerShell | Installer included | Not empirically tested on Windows. |
| Codex Skill | Official user/project paths documented | File installation does not prove the agent loaded it; no empirical discovery claim. |
| Claude Code Skill | Official user/project paths documented | File installation does not prove the agent loaded it; no empirical discovery claim. |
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
