param(
    [string]$Message = "",
    [switch]$RefreshDashboard
)

$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot

if ($RefreshDashboard) {
    python -m scripts.daily_orchestrator --mode slot --slot 12_dashboard_render
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

if ([string]::IsNullOrWhiteSpace($Message)) {
    $stamp = Get-Date -Format "yyyy-MM-dd HH:mm"
    $Message = "chore: update personal dev hub ($stamp)"
}

git add -A
$status = git status --porcelain
if (-not [string]::IsNullOrWhiteSpace($status)) {
    git commit -m $Message
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
} else {
    Write-Host "No local uncommitted edits." -ForegroundColor Yellow
}

git pull --rebase --autostash origin main
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

git push origin main
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "Synced to https://github.com/Ajeesh-iv/personal-dev-hub" -ForegroundColor Green
