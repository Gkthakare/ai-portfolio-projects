# Starts NPC FastAPI on :8000. Logs to scripts/logs/
# Optional: $env:PORTFOLIO_PYTHON = "py -3.12"

. "$PSScriptRoot\_common.ps1"

$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
Initialize-PortfolioLogging -SessionLogPath (Join-Path $PortfolioLogsDir "npc-start-$stamp.log")
Write-PortfolioLog -Level INFO "start-npc-backend.ps1"

$svcLog = Join-Path $PortfolioLogsDir "npc-backend-$stamp.log"
$dir = Join-Path $PortfolioRepoRoot "npc-game-backend"
if (-not (Test-Path (Join-Path $dir ".env"))) {
    Write-PortfolioLog -Level WARN ".env missing in npc-game-backend - copy .env.example to .env (API calls will fail until set)."
}

$py = Get-PortfolioPythonPrefix
$cmd = "$py -m uvicorn app.main:app --host 127.0.0.1 --port 8000"
Start-CmdBackgroundService -WorkingDirectory $dir -CommandLine $cmd -ServiceLogPath $svcLog -BannerTitle "NPC backend (uvicorn :8000)"
Write-PortfolioLog -Level INFO "Service log: $svcLog"
Write-PortfolioLog -Level INFO "Session log: $($global:PortfolioSessionLogPath)"
