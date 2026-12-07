# Local diagnostics

Run:

~~~sh
pipelineforge doctor
pipelineforge doctor --json
pipelineforge doctor --check-updates
~~~

The default check is local: Python and PipelineForge versions, PATH presence, PyYAML import, package location, pipx, host executables, Skill paths, write access for existing directories, and integrity of Skills listed in user and current-project manifests.

--json emits the same checks as JSON for automation. host_detected and skill_installed are CLI/filesystem observations; they do not verify agent discovery or activation. If a personal path is absent, the permission check reports needs_attention without creating directories.

--check-updates is opt-in and makes an anonymous GET request to GitHub Releases. It does not read gh tokens or send project data. It reports a published version only and installs nothing. Network errors are reported as unavailable without changing local diagnostics. The comparison supports stable X.Y.Z versions; prereleases are reported as unknown.
