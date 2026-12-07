# Upgrade PipelineForge

Upgrades are explicit; the CLI never upgrades itself. Obtain a wheel from a trusted release and copy its SHA-256 from the published release record. If pipx is below the minimum version, update pipx through its official manager first. The minimum is based on the [official pipx changelog](https://pipx.pypa.io/stable/changelog.html), which documents transactional recovery for forced installs. After checking the digest:

~~~sh
pipelineforge upgrade --wheel /path/to/pipelineforge-0.2.0-py3-none-any.whl --sha256 TRUSTED_SHA256
pipelineforge --version
pipelineforge doctor
~~~

The command requires a local wheel, matching SHA-256, and distribution metadata named PipelineForge. It requires pipx 1.19.3 or newer; that release's documentation records restoration of the previous install when a forced replacement fails. It delegates replacement to pipx and does not contact an index itself. pipx may resolve the wheel's declared dependencies from the configured Python index; PipelineForge packages include no telemetry.

To update only the Skill, run pipelineforge install-skill. It replaces only an unchanged managed copy. Installers also accept --wheel and --sha256 when selecting a local package version.

Do not trust a digest calculated from a downloaded file without verifying provenance: a hash checks byte equality, not who published the wheel. This version is not published to PyPI and does not implement automatic downloads.
