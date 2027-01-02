# Snippet Spotlight — 2027-01-02

> Selected: `powershell/quick_git_sync.ps1` • Updated `2027-01-02 14:24 IST` (`2027-01-02 08:54 UTC`)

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
