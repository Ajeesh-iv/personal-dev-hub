# Snippet Spotlight — 2026-12-30

> Selected: `powershell/quick_git_sync.ps1` • Updated `2026-12-30 16:44 IST` (`2026-12-30 11:14 UTC`)

```ps1
param(
    [string]$Message = ""
)

$ErrorActionPreference = "Stop"
if ([string]::IsNullOrWhiteSpace($Message)) {
    $Message = "chore: sync personal dev hub ($(Get-Date -Format 'yyyy-MM-dd HH:mm'))"
}

git add -A
if (git status --porcelain) {
    git commit -m $Message
}
git pull --rebase --autostash origin main
git push origin main
```
