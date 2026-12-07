# Installation

## Requirements

- Python 3.11 or newer.
- pipx to install the isolated user-level CLI; 1.19.3+ when installing/replacing from a wheel with transactional rollback.
- A local PipelineForge checkout or wheel.
- Codex and/or Claude Code only when installing the Skill.

No administrator privileges, credentials, runners, or permanent services are required. Installers do not download or execute remote scripts. Package installation may need PyYAML from the configured Python index if it is not available locally.

## Local checkout

macOS/Linux:

~~~sh
./install.sh
pipelineforge --version
pipelineforge doctor
~~~

Windows PowerShell:

~~~powershell
.\install.ps1
pipelineforge --version
pipelineforge doctor
~~~

Common options for both installers:

~~~text
--cli-only
--skill-only
--scope user|project
--agent codex|claude|both
--wheel FILE --sha256 DIGEST
--non-interactive
~~~

The default uses pipx for the CLI and copies one canonical Skill to both hosts' user locations. --scope project places the Skill in the current project's host directory; the CLI remains user-scoped through pipx. --skill-only requires pipelineforge to already be on PATH. Repeating installation is idempotent while managed files are unchanged; conflicts are refused.

Select a version by checking out a verified commit/tag or by using a local wheel whose digest comes from a trusted release record. Scripts check SHA-256 and the distribution name before invoking pipx. The installer is not downloaded from the network.

## CLI in a project virtual environment

To isolate the CLI inside an existing project environment:

~~~sh
python -m venv .venv
. .venv/bin/activate
python -m pip install /path/to/pipelineforge-checkout
pipelineforge doctor
~~~

PowerShell:

~~~powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install C:\path\to\pipelineforge-checkout
pipelineforge doctor
~~~

The user manages and updates that virtual environment with pip; pipelineforge uninstall does not delete it. To remove only a project's Skill, run pipelineforge uninstall --component skills --scope project --root PATH.

## Verification

pipelineforge --version prints the installed version. pipelineforge doctor checks Python, package metadata, PATH, PyYAML, location, detected hosts, Skill paths, permissions, and integrity of registered Skills. Use --json for automation. Update checks are opt-in.

See [Agent Skills](agent-skills.en.md), [upgrading](upgrade.en.md), [uninstalling](uninstall.en.md), [Doctor](doctor.en.md), and [compatibility and troubleshooting](compatibility.en.md).
