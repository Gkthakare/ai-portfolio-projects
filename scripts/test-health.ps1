# Quick health probe for all HTTP dev endpoints. Logs to scripts/logs/test-health-*.log

$ErrorActionPreference = "Continue"
. "$PSScriptRoot\_common.ps1"

$sessionStamp = Get-Date -Format "yyyyMMdd-HHmmss"
Initialize-PortfolioLogging -SessionLogPath (Join-Path $PortfolioLogsDir "test-health-$sessionStamp.log")

Write-PortfolioLog -Level INFO "test-health.ps1"

function Test-OneUrl {
    param([string]$Name, [string]$Url)
    try {
        $resp = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 10
        $ok = $resp.StatusCode -ge 200 -and $resp.StatusCode -lt 400
        if ($ok) {
            Write-PortfolioLog -Level OK "${Name}: HTTP $($resp.StatusCode) ($Url)"
            return $true
        }
        Write-PortfolioLog -Level ERROR "${Name}: HTTP $($resp.StatusCode) ($Url)"
        return $false
    }
    catch {
        Write-PortfolioLog -Level ERROR "${Name}: FAILED ($Url) - $($_.Exception.Message)"
        return $false
    }
}

$allOk = $true
if (-not (Test-OneUrl -Name "NPC backend /health" -Url "http://127.0.0.1:8000/health")) { $allOk = $false }
if (-not (Test-OneUrl -Name "RAG backend /health" -Url "http://127.0.0.1:8001/health")) { $allOk = $false }

$feUrls = @("http://127.0.0.1:5173/", "http://localhost:5173/", "http://[::1]:5173/")
$feOk = $false
$feErr = $null
foreach ($u in $feUrls) {
    try {
        $resp = Invoke-WebRequest -Uri $u -UseBasicParsing -TimeoutSec 10
        if ($resp.StatusCode -ge 200 -and $resp.StatusCode -lt 400) {
            Write-PortfolioLog -Level OK "RAG frontend: HTTP $($resp.StatusCode) ($u)"
            $feOk = $true
            break
        }
    }
    catch {
        $feErr = $_.Exception.Message
    }
}
if (-not $feOk) {
    Write-PortfolioLog -Level ERROR "RAG frontend: not reachable on port 5173 (tried 127.0.0.1, localhost, ::1). Last error: $feErr. Start: .\scripts\start-all.ps1 -KillExisting or cd rag-saas\frontend; npm run dev"
    $allOk = $false
}

if ($allOk) {
    Write-PortfolioLog -Level OK "All probes passed."
    exit 0
}
else {
    Write-PortfolioLog -Level ERROR "One or more probes failed. See: $($global:PortfolioSessionLogPath)"
    exit 1
}
