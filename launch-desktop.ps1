$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Url = "http://127.0.0.1:8787"
$BootstrapUrl = "$Url/api/bootstrap"
$PidPath = Join-Path $Root "data\jin-server.pid"

function Test-JinServer {
    try {
        $response = Invoke-WebRequest -Uri $BootstrapUrl -UseBasicParsing -TimeoutSec 1
        return ($response.StatusCode -ge 200 -and $response.StatusCode -lt 500)
    } catch {
        return $false
    }
}

function Find-AppBrowser {
    $candidates = @(
        "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe",
        "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe",
        "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
        "$env:ProgramFiles\Google\Chrome\Application\chrome.exe"
    )

    foreach ($candidate in $candidates) {
        if ($candidate -and (Test-Path -LiteralPath $candidate)) {
            return $candidate
        }
    }

    return $null
}

if (-not (Test-JinServer)) {
    $python = (Get-Command python -ErrorAction Stop).Source
    $process = Start-Process `
        -FilePath $python `
        -ArgumentList @("app.py") `
        -WorkingDirectory $Root `
        -WindowStyle Hidden `
        -PassThru

    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $PidPath) | Out-Null
    Set-Content -LiteralPath $PidPath -Value $process.Id -Encoding ASCII

    $ready = $false
    for ($i = 0; $i -lt 20; $i++) {
        Start-Sleep -Milliseconds 250
        if (Test-JinServer) {
            $ready = $true
            break
        }
    }

    if (-not $ready) {
        throw "Jin server did not start on $Url"
    }
}

$browser = Find-AppBrowser
if ($browser) {
    Start-Process -FilePath $browser -ArgumentList @("--app=$Url", "--window-size=1280,900")
} else {
    Start-Process $Url
}

