# Starts RAG FastAPI on :8001. Logs to scripts/logs/

. "$PSScriptRoot\_common.ps1"

$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
Initialize-PortfolioLogging -SessionLogPath (Join-Path $PortfolioLogsDir "rag-be-start-$stamp.log")
Write-PortfolioLog -Level INFO "start-rag-backend.ps1"

$svcLog = Join-Path $PortfolioLogsDir "rag-backend-$stamp.log"
$dir = Join-Path $PortfolioRepoRoot "rag-saas\backend"
if (-not (Test-Path (Join-Path $dir ".env"))) {
    Write-PortfolioLog -Level WARN ".env missing in rag-saas\backend - copy .env.example to .env"
}

$py = Get-PortfolioPythonPrefix
$cmd = "$py -m uvicorn app.main:app --host 127.0.0.1 --port 8001"
Start-CmdBackgroundService -WorkingDirectory $dir -CommandLine $cmd -ServiceLogPath $svcLog -BannerTitle "RAG backend (uvicorn :8001)"
Write-PortfolioLog -Level INFO "Service log: $svcLog"
