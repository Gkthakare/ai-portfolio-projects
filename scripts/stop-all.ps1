# Stops listeners on dev ports used by this portfolio (8000, 8001, 5173).
# Run from PowerShell:  .\scripts\stop-all.ps1

$ErrorActionPreference = "Continue"
. "$PSScriptRoot\_common.ps1"

$sessionStamp = Get-Date -Format "yyyyMMdd-HHmmss"
Initialize-PortfolioLogging -SessionLogPath (Join-Path $PortfolioLogsDir "stop-$sessionStamp.log")
Write-PortfolioLog -Level INFO "stop-all.ps1 - repo: $PortfolioRepoRoot"

Stop-PortfolioDevPorts -Ports @(8000, 8001, 5173)

Write-PortfolioLog -Level OK "stop-all complete. Session log: $($global:PortfolioSessionLogPath)"
