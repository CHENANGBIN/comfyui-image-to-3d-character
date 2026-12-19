# Windows PowerShell 5.1 and PowerShell 7. Keep arguments separate for paths with spaces.
param(
    [string]$InstallRoot = (Split-Path -Parent $PSScriptRoot),
    [ValidateSet("all", "chibi")]
    [string]$Profile = "all",
    [string]$TorchIndexUrl = "https://download.pytorch.org/whl/cu128",
    [switch]$SkipModels
)
$ErrorActionPreference = "Stop"
$root = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($InstallRoot)
$installer = Join-Path $PSScriptRoot "setup_windows.py"
$arguments = @($installer, "--root", $root, "--profile", $Profile.ToLowerInvariant(), "--torch-index", $TorchIndexUrl)
if ($SkipModels) { $arguments += "--skip-models" }
& python @arguments
exit $LASTEXITCODE
