# Shared helpers for portfolio dev scripts. Dot-source from other scripts:
#   . "$PSScriptRoot\_common.ps1"

$global:PortfolioRepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$global:PortfolioScriptsDir = $PSScriptRoot
$global:PortfolioLogsDir = Join-Path $global:PortfolioScriptsDir "logs"

function Get-LogTimestamp {
    return Get-Date -Format "yyyy-MM-dd HH:mm:ss"
}

function Initialize-PortfolioLogging {
    param(
        [Parameter(Mandatory = $true)][string]$SessionLogPath
    )
    $global:PortfolioSessionLogPath = $SessionLogPath
    if (-not (Test-Path $global:PortfolioLogsDir)) {
        New-Item -ItemType Directory -Path $global:PortfolioLogsDir -Force | Out-Null
    }
}

function Write-PortfolioLog {
    param(
        [Parameter(Mandatory = $true)][string]$Message,
        [ValidateSet("INFO", "WARN", "ERROR", "OK")][string]$Level = "INFO"
    )
    $ts = Get-LogTimestamp
    $line = "$ts | $Level | $Message"
    Write-Host $line
    if ($global:PortfolioSessionLogPath) {
        Add-Content -Path $global:PortfolioSessionLogPath -Value $line -Encoding UTF8
    }
}

function Write-PortfolioLogException {
    param(
        [Parameter(Mandatory = $true)]$Exception,
        [string]$Context = ""
    )
    $ts = Get-LogTimestamp
    $msg = if ($Context) { "$Context - $($Exception.Exception.Message)" } else { $Exception.Exception.Message }
    Write-PortfolioLog -Level ERROR -Message $msg
    $stack = $Exception.ScriptStackTrace
    if (-not $stack) { $stack = $Exception.Exception.StackTrace }
    if ($stack) {
        Add-Content -Path $global:PortfolioSessionLogPath -Value "$ts | ERROR | $stack" -Encoding UTF8
    }
}

function Get-PortfolioPythonPrefix {
    # Returns a string usable after "cd" in cmd.exe, e.g. py -3.12 or py -3.11 or python
    $override = $env:PORTFOLIO_PYTHON.Trim()
    if ($override) { return $override }

    if (Get-Command py -ErrorAction SilentlyContinue) {
        foreach ($ver in @("-3.12", "-3.11", "-3.10")) {
            & py $ver -c "import sys" 2>$null
            if ($LASTEXITCODE -eq 0) { return "py $ver" }
        }
        return "py"
    }
    return "python"
}

function Test-CommandExists {
    param([Parameter(Mandatory = $true)][string]$Name)
    return [bool](Get-Command $Name -ErrorAction SilentlyContinue)
}

function Get-ChromePath {
    $candidates = @(
        Join-Path ${env:ProgramFiles} "Google\Chrome\Application\chrome.exe"
        Join-Path ${env:ProgramFiles(x86)} "Google\Chrome\Application\chrome.exe"
        Join-Path $env:LOCALAPPDATA "Google\Chrome\Application\chrome.exe"
    )
    foreach ($p in $candidates) {
        if (Test-Path $p) { return $p }
    }
    return $null
}

function Open-ChromeTabs {
    param(
        [Parameter(Mandatory = $true)][string[]]$Urls
    )
    $chrome = Get-ChromePath
    if (-not $chrome) {
        Write-PortfolioLog -Level WARN "Chrome not found; open URLs manually: $($Urls -join ' ')"
        return
    }
    $args = @()
    foreach ($u in $Urls) { $args += $u }
    Start-Process -FilePath $chrome -ArgumentList $args | Out-Null
    Write-PortfolioLog -Level OK "Opened Chrome with $($Urls.Count) tab(s)."
}

function Test-HttpOk {
    param(
        [Parameter(Mandatory = $true)][string]$Url,
        [int]$TimeoutSec = 15
    )
    try {
        $resp = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec $TimeoutSec
        return $resp.StatusCode -ge 200 -and $resp.StatusCode -lt 400
    }
    catch {
        return $false
    }
}

function Wait-ForHttp {
    param(
        [Parameter(Mandatory = $true)][string]$Url,
        [string]$Name = "service",
        [int]$TimeoutSec = 90,
        [int]$IntervalSec = 2
    )
    $deadline = (Get-Date).AddSeconds($TimeoutSec)
    while ((Get-Date) -lt $deadline) {
        if (Test-HttpOk -Url $Url -TimeoutSec 5) {
            Write-PortfolioLog -Level OK "$Name responded OK at $Url"
            return $true
        }
        Start-Sleep -Seconds $IntervalSec
    }
    Write-PortfolioLog -Level ERROR "$Name did not become ready within ${TimeoutSec}s ($Url)"
    return $false
}

function Test-PortInUse {
    param([Parameter(Mandatory = $true)][int]$Port)
    $c = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
    return [bool]$c
}

function Write-ServiceLogBanner {
    param(
        [Parameter(Mandatory = $true)][string]$ServiceLogPath,
        [Parameter(Mandatory = $true)][string]$Title
    )
    $ts = Get-LogTimestamp
    $banner = "`r`n======== $Title | started $ts ========`r`n"
    [System.IO.File]::AppendAllText($ServiceLogPath, $banner)
}

function Start-CmdBackgroundService {
    param(
        [Parameter(Mandatory = $true)][string]$WorkingDirectory,
        [Parameter(Mandatory = $true)][string]$CommandLine,
        [Parameter(Mandatory = $true)][string]$ServiceLogPath,
        [Parameter(Mandatory = $true)][string]$BannerTitle
    )
    Write-ServiceLogBanner -ServiceLogPath $ServiceLogPath -Title $BannerTitle
    # cmd /c runs command; >> and 2>&1 append stdout+stderr to log from cmd's perspective
    $wrapped = "cd /d `"$WorkingDirectory`" && $CommandLine >> `"$ServiceLogPath`" 2>&1"
    Start-Process -FilePath "cmd.exe" -ArgumentList "/c", $wrapped -WindowStyle Minimized
    Write-PortfolioLog -Level INFO "Launched background cmd for: $BannerTitle (log: $ServiceLogPath)"
}

function Stop-PortfolioDevPorts {
    param(
        [int[]]$Ports = @(8000, 8001, 5173)
    )
    foreach ($port in $Ports) {
        try {
            $conns = @(Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue)
            foreach ($c in $conns) {
                $procId = $c.OwningProcess
                try {
                    $p = Get-Process -Id $procId -ErrorAction Stop
                    Write-PortfolioLog -Level INFO "Stopping PID $procId ($($p.ProcessName)) on port $port"
                    Stop-Process -Id $procId -Force -ErrorAction Stop
                }
                catch {
                    Write-PortfolioLog -Level WARN "Could not stop PID $procId on port $port - $($_.Exception.Message)"
                }
            }
        }
        catch {
            Write-PortfolioLog -Level WARN "Port $port cleanup: $($_.Exception.Message)"
        }
    }
}
