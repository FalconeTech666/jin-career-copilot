$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$PidPath = Join-Path $Root "data\jin-server.pid"

if (-not (Test-Path -LiteralPath $PidPath)) {
    Write-Host "Jin server PID file not found. Nothing to stop."
    exit 0
}

$pidValue = (Get-Content -LiteralPath $PidPath -Encoding ASCII | Select-Object -First 1).Trim()
if (-not $pidValue) {
    Remove-Item -LiteralPath $PidPath -Force
    Write-Host "Empty PID file removed."
    exit 0
}

$process = Get-Process -Id ([int]$pidValue) -ErrorAction SilentlyContinue
if ($process) {
    Stop-Process -Id $process.Id
    Write-Host "Jin server stopped. PID: $pidValue"
} else {
    Write-Host "Jin server process is not running. PID: $pidValue"
}

Remove-Item -LiteralPath $PidPath -Force

