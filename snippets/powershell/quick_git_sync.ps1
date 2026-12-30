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
