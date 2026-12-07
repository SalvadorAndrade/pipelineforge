[CmdletBinding()]
param(
    [ValidateSet("user", "project")][string]$Scope = "user",
    [ValidateSet("codex", "claude", "both")][string]$Agent = "both"
)
$ErrorActionPreference = "Stop"
if (-not (Get-Command pipelineforge -ErrorAction SilentlyContinue)) {
    throw "pipelineforge CLI is required to inspect its ownership manifest safely."
}
$cliArgs = @("uninstall", "--component", "skills", "--scope", $Scope, "--agent", $Agent)
if ($Scope -eq "project") { $cliArgs += @("--root", (Get-Location).Path) }
& pipelineforge @cliArgs
if ($LASTEXITCODE -ne 0) { throw "Managed skill uninstall failed." }
if ($Scope -eq "user") {
    & pipelineforge uninstall --component cli
    if ($LASTEXITCODE -ne 0) { throw "CLI uninstall failed." }
}
