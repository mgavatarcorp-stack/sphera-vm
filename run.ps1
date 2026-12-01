$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$serverScript = Join-Path $repoRoot "active\modules\Server\goose_server_sphera.py"

if (-not (Test-Path $serverScript)) {
    Write-Error "Could not find server script at $serverScript"
}

Write-Host ""
Write-Host "Starting Sphera backend..." -ForegroundColor Cyan
Write-Host "Server: $serverScript" -ForegroundColor DarkGray
Write-Host "URL: http://localhost:8080" -ForegroundColor Green
Write-Host ""

python $serverScript
