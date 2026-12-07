# Uninstall PipelineForge

To remove the complete user installation:

~~~sh
./uninstall.sh
~~~

In PowerShell:

~~~powershell
.\uninstall.ps1
~~~

The scripts consult the ownership manifest before removing the Skill and use pipx to remove its CLI. If a managed file was changed, it is preserved and the conflict is reported. Unrelated settings and Skills are not removed.

To remove only Skills:

~~~sh
pipelineforge uninstall --component skills --scope user --agent both
pipelineforge uninstall --component skills --scope project --root /path/to/project --agent codex
~~~

For a CLI installed in a project virtual environment, remove that environment with its manager after checking its path. PipelineForge's uninstall command never deletes an arbitrary virtual environment.
