[CmdletBinding()]
param(
    [ValidateSet("user", "project")][string]$Scope = "user",
    [ValidateSet("codex", "claude", "both")][string]$Agent = "both",
    [switch]$CliOnly,
    [switch]$SkillOnly,
    [string]$Wheel,
    [string]$Sha256,
    [switch]$NonInteractive
)
$ErrorActionPreference = "Stop"
if ($CliOnly -and $SkillOnly) { throw "Choose only one of -CliOnly or -SkillOnly." }
$pipxCommand = Get-Command pipx -ErrorAction SilentlyContinue
if (-not $SkillOnly -and -not $pipxCommand) {
    throw "pipx is required. Install it using the official pipx guide, then rerun this script."
}
if ($Wheel) {
    if (-not $Sha256) { throw "-Wheel requires -Sha256." }
    $wheelItem = Get-Item -Force -LiteralPath $Wheel
    if ($wheelItem.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Refusing a symlink/reparse-point wheel path." }
    $actual = (Get-FileHash -LiteralPath $Wheel -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($actual -ne $Sha256.ToLowerInvariant()) { throw "Wheel SHA-256 mismatch; nothing was installed." }
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $archive = [System.IO.Compression.ZipFile]::OpenRead((Resolve-Path -LiteralPath $Wheel).Path)
    try {
        $metadataEntries = @($archive.Entries | Where-Object { $_.FullName -match '\.dist-info/METADATA$' })
        if ($metadataEntries.Count -ne 1) { throw "Wheel has invalid distribution metadata." }
        $reader = [System.IO.StreamReader]::new($metadataEntries[0].Open())
        try { $metadata = $reader.ReadToEnd() } finally { $reader.Dispose() }
        if ($metadata -notmatch '(?im)^Name:\s*pipelineforge\s*$') { throw "Wheel is not the PipelineForge distribution." }
    } finally { $archive.Dispose() }
    $pipxVersionText = (& $pipxCommand.Source --version).Trim()
    try { $pipxVersion = [version]$pipxVersionText } catch { throw "Could not parse pipx version." }
    if ($pipxVersion -lt [version]"1.19.3") { throw "Wheel replacement requires pipx 1.19.3 or newer for transactional rollback." }
}
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$target = if ($Scope -eq "project") { (Get-Location).Path } else { $null }
$hadCli = [bool](Get-Command pipelineforge -ErrorAction SilentlyContinue)
$installedByRun = $false
try {
    if (-not $SkillOnly) {
        if ($Wheel) {
            & $pipxCommand.Source install --force $Wheel
            if ($LASTEXITCODE -ne 0) { throw "pipx could not install the verified wheel." }
        } else {
            $listing = & $pipxCommand.Source list --short 2>$null
            $found = $listing | Where-Object { $_ -match '^pipelineforge(?:\s|$)' }
            if (-not $found) {
                & $pipxCommand.Source install $root
                if ($LASTEXITCODE -ne 0) { throw "pipx could not install PipelineForge from this checkout." }
                $installedByRun = $true
            }
        }
    }
    if (-not $CliOnly) {
        if (-not (Get-Command pipelineforge -ErrorAction SilentlyContinue)) {
            throw "pipelineforge is not on PATH. Reopen the terminal or run pipx ensurepath."
        }
        $cliArgs = @("install-skill", "--scope", $Scope, "--agent", $Agent)
        if ($Scope -eq "project") { $cliArgs += @("--root", $target) }
        & pipelineforge @cliArgs
        if ($LASTEXITCODE -ne 0) { throw "Skill installation failed; review the diagnostic above." }
    }
} catch {
    if ($installedByRun -and -not $hadCli) {
        & $pipxCommand.Source uninstall pipelineforge 2>$null | Out-Null
    }
    throw
}
Write-Output "PipelineForge installation complete. Run: pipelineforge doctor"
