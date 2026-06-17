<#
.SYNOPSIS
  Starts NPC backend (:8000), RAG backend (:8001), RAG frontend (:5173), waits for health, opens Chrome.

.PARAMETER KillExisting
  Stop processes listening on 8000, 8001, 5173 before starting.

.PARAMETER NoChrome
  Do not launch Chrome.

.PARAMETER SkipFrontend
  Skip Vite (5173) - useful if Node/npm is not installed.

.EXAMPLE
  cd C:\Users\intru\ai-portfolio-projects
  .\scripts\start-all.ps1 -KillExisting
#>
param(
    [switch]$KillExisting,
    [switch]$NoChrome,
    [switch]$SkipFrontend
)

$ErrorActionPreference = "Continue"
. "$PSScriptRoot\_common.ps1"

$sessionStamp = Get-Date -Format "yyyyMMdd-HHmmss"
$sessionLog = Join-Path $PortfolioLogsDir "session-$sessionStamp.log"
Initialize-PortfolioLogging -SessionLogPath $sessionLog

Write-PortfolioLog -Level INFO "start-all.ps1 | repo=$PortfolioRepoRoot | KillExisting=$KillExisting | SkipFrontend=$SkipFrontend"

if ($KillExisting) {
    Write-PortfolioLog -Level INFO "Stopping existing listeners on 8000, 8001, 5173..."
    Stop-PortfolioDevPorts -Ports @(8000, 8001, 5173)
    Start-Sleep -Seconds 2
}

# Preflight
$pyHint = Get-PortfolioPythonPrefix
Write-PortfolioLog -Level INFO "Python launcher: $pyHint (override with `$env:PORTFOLIO_PYTHON)"

if (-not (Test-CommandExists -Name "npm") -and -not $SkipFrontend) {
    Write-PortfolioLog -Level WARN "npm not found - use -SkipFrontend or install Node.js LTS."
    $SkipFrontend = $true
}

# Launch services (each writes its own service log + entries to this session via child scripts? Child scripts use their own session log - OK)
# We inline launches so one session log captures everything.

$npcSvc = Join-Path $PortfolioLogsDir "npc-backend-$sessionStamp.log"
$ragSvc = Join-Path $PortfolioLogsDir "rag-backend-$sessionStamp.log"
$feSvc = Join-Path $PortfolioLogsDir "rag-frontend-$sessionStamp.log"

$npcDir = Join-Path $PortfolioRepoRoot "npc-game-backend"
$ragDir = Join-Path $PortfolioRepoRoot "rag-saas\backend"
$feDir = Join-Path $PortfolioRepoRoot "rag-saas\frontend"

foreach ($pair in @(
        @{ Path = Join-Path $npcDir ".env"; Name = "npc-game-backend" }
        @{ Path = Join-Path $ragDir ".env"; Name = "rag-saas\backend" }
    )) {
    if (-not (Test-Path $pair.Path)) {
        Write-PortfolioLog -Level WARN ".env missing for $($pair.Name) - copy .env.example; OpenAI calls may fail."
    }
}

$py = Get-PortfolioPythonPrefix

if (Test-PortInUse -Port 8000) {
    Write-PortfolioLog -Level WARN "Port 8000 already in use - start may fail. Use -KillExisting."
}
$cmdNpc = "$py -m uvicorn app.main:app --host 127.0.0.1 --port 8000"
Start-CmdBackgroundService -WorkingDirectory $npcDir -CommandLine $cmdNpc -ServiceLogPath $npcSvc -BannerTitle "NPC backend"

if (Test-PortInUse -Port 8001) {
    Write-PortfolioLog -Level WARN "Port 8001 already in use - start may fail. Use -KillExisting."
}
$cmdRag = "$py -m uvicorn app.main:app --host 127.0.0.1 --port 8001"
Start-CmdBackgroundService -WorkingDirectory $ragDir -CommandLine $cmdRag -ServiceLogPath $ragSvc -BannerTitle "RAG backend"

if (-not $SkipFrontend) {
    if (-not (Test-Path (Join-Path $feDir "node_modules"))) {
        Write-PortfolioLog -Level INFO "Running npm install in rag-saas\frontend (logs appended to $feSvc)..."
        Write-ServiceLogBanner -ServiceLogPath $feSvc -Title "npm install"
        $npmCmd = "cd /d `"$feDir`" && npm install >> `"$feSvc`" 2>&1"
        $npmProc = Start-Process -FilePath "cmd.exe" -ArgumentList "/c", $npmCmd -Wait -NoNewWindow -PassThru
        if ($npmProc.ExitCode -ne 0) {
            Write-PortfolioLog -Level ERROR "npm install failed (exit $($npmProc.ExitCode)) - see $feSvc"
        }
    }
    if (Test-PortInUse -Port 5173) {
        Write-PortfolioLog -Level WARN "Port 5173 already in use - start may fail. Use -KillExisting."
    }
    Start-CmdBackgroundService -WorkingDirectory $feDir -CommandLine "npm run dev" -ServiceLogPath $feSvc -BannerTitle "RAG frontend"
}

Write-PortfolioLog -Level INFO "Waiting for backends (health checks)..."

$okNpc = Wait-ForHttp -Url "http://127.0.0.1:8000/health" -Name "NPC backend" -TimeoutSec 120 -IntervalSec 2
$okRag = Wait-ForHttp -Url "http://127.0.0.1:8001/health" -Name "RAG backend" -TimeoutSec 120 -IntervalSec 2

$okFe = $true
if (-not $SkipFrontend) {
    $okFe = Wait-ForHttp -Url "http://127.0.0.1:5173/" -Name "RAG frontend" -TimeoutSec 180 -IntervalSec 2
}

# Optional API smoke (no API key required)
if ($okNpc) {
    try {
        $j = Invoke-RestMethod -Uri "http://127.0.0.1:8000/health" -TimeoutSec 10
        Write-PortfolioLog -Level OK "NPC /health JSON: $($j | ConvertTo-Json -Compress)"
    }
    catch {
        Write-PortfolioLogException -Exception $_ -Context "NPC health JSON"
    }
}
if ($okRag) {
    try {
        $j = Invoke-RestMethod -Uri "http://127.0.0.1:8001/health" -TimeoutSec 10
        Write-PortfolioLog -Level OK "RAG /health JSON: $($j | ConvertTo-Json -Compress)"
    }
    catch {
        Write-PortfolioLogException -Exception $_ -Context "RAG health JSON"
    }
}

if ($okNpc -and $okRag -and $okFe) {
    Write-PortfolioLog -Level OK "All targeted services responded OK."
}
else {
    Write-PortfolioLog -Level ERROR "One or more services failed readiness - check service logs under scripts/logs"
}

Write-PortfolioLog -Level INFO "Service logs: $npcSvc | $ragSvc | $(if (-not $SkipFrontend) { $feSvc } else { '(frontend skipped)' })"
Write-PortfolioLog -Level INFO "Session log (this run): $sessionLog"

if (-not $NoChrome) {
    $urls = @(
        "http://127.0.0.1:8000/docs"
        "http://127.0.0.1:8001/docs"
    )
    if (-not $SkipFrontend) {
        $urls += "http://127.0.0.1:5173/"
    }
    Open-ChromeTabs -Urls $urls
}
else {
    Write-PortfolioLog -Level INFO "Skipping Chrome (-NoChrome). URLs: http://127.0.0.1:8000/docs , http://127.0.0.1:8001/docs , http://127.0.0.1:5173/"
}

Write-PortfolioLog -Level OK "start-all.ps1 finished."
