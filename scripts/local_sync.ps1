param(
    [ValidateSet("scheduled", "catchup")]
    [string]$Mode = "scheduled"
)

$ErrorActionPreference = "Continue"
$RepoRoot = Split-Path -Parent $PSScriptRoot
Set-Location -Path $RepoRoot

$LogDir = Join-Path $RepoRoot "logs"
if (-not (Test-Path $LogDir)) {
    New-Item -ItemType Directory -Path $LogDir -Force | Out-Null
}
$LogFile = Join-Path $LogDir "local-sync.log"

function Write-SyncLog {
    param([string]$Text)
    $stamp = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")
    Add-Content -Path $LogFile -Value "[$stamp] $Text"
}

try {
    git fetch origin main 2>&1 | Out-Null
    git pull --rebase --autostash origin main 2>&1 | Out-Null

    $utcDate = (Get-Date).ToUniversalTime().ToString("yyyy-MM-dd")
    $utcHour = (Get-Date).ToUniversalTime().Hour
    $commitsToday = @(git log "--since=${utcDate}T00:00:00Z" "--author=perfectjeenie@gmail.com" --oneline 2>$null).Count

    $effectiveMode = $Mode
    if ($utcHour -ge 15 -and $commitsToday -lt 10) {
        $effectiveMode = "catchup"
    }

    if ($commitsToday -lt 12) {
        $output = python -m scripts.daily_orchestrator --mode $effectiveMode --commit 2>&1
        Write-SyncLog ("Mode=$effectiveMode CommitsBefore=$commitsToday -> " + ($output -join " | "))
    } else {
        Write-SyncLog "Skipped: $commitsToday commits already recorded for $utcDate."
    }

    for ($attempt = 1; $attempt -le 3; $attempt++) {
        git pull --rebase --autostash origin main 2>&1 | Out-Null
        git push origin main 2>&1 | Out-Null
        if ($LASTEXITCODE -eq 0) {
            Write-SyncLog "Push succeeded (attempt $attempt)."
            break
        }
        Start-Sleep -Seconds 2
    }
} catch {
    Write-SyncLog "Sync error: $($_.Exception.Message)"
    exit 1
}
