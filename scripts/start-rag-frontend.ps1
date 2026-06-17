# Starts Vite dev server for RAG UI on :5173. Logs to scripts/logs/

. "$PSScriptRoot\_common.ps1"

$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
Initialize-PortfolioLogging -SessionLogPath (Join-Path $PortfolioLogsDir "rag-fe-start-$stamp.log")
Write-PortfolioLog -Level INFO "start-rag-frontend.ps1"

if (-not (Test-CommandExists -Name "npm")) {
    Write-PortfolioLog -Level ERROR "npm not found in PATH. Install Node.js LTS."
    exit 1
}

$svcLog = Join-Path $PortfolioLogsDir "rag-frontend-$stamp.log"
$dir = Join-Path $PortfolioRepoRoot "rag-saas\frontend"
if (-not (Test-Path (Join-Path $dir "node_modules"))) {
    Write-PortfolioLog -Level INFO "node_modules missing - running npm install (first run may take a minute)."
    Write-ServiceLogBanner -ServiceLogPath $svcLog -Title "npm install"
    $npmCmd = "cd /d `"$dir`" && npm install >> `"$svcLog`" 2>&1"
    $npmProc = Start-Process -FilePath "cmd.exe" -ArgumentList "/c", $npmCmd -Wait -NoNewWindow -PassThru
    if ($npmProc.ExitCode -ne 0) {
        Write-PortfolioLog -Level ERROR "npm install failed (exit $($npmProc.ExitCode)) - see $svcLog"
        exit 1
    }
}

Start-CmdBackgroundService -WorkingDirectory $dir -CommandLine "npm run dev" -ServiceLogPath $svcLog -BannerTitle "RAG frontend (vite :5173)"
Write-PortfolioLog -Level INFO "Service log: $svcLog"
