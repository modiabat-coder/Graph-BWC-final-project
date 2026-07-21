$ErrorActionPreference = "Stop"

$source = [System.IO.Path]::GetFullPath($PSScriptRoot)
$target = [System.IO.Path]::GetFullPath(
    "C:\Users\ASUS\Desktop\final_project"
)

if (Test-Path -LiteralPath $target) {
    $existingItems = @(Get-ChildItem -LiteralPath $target -Force)
    if ($existingItems.Count -gt 0) {
        throw "The destination is not empty: $target"
    }
} else {
    New-Item -ItemType Directory -Path $target | Out-Null
}

& robocopy $source $target /E /XD (Join-Path $source ".runtime") /R:2 /W:1 /NP
$copyExitCode = $LASTEXITCODE

if ($copyExitCode -ge 8) {
    throw "Robocopy failed with exit code $copyExitCode."
}

Write-Host ""
Write-Host "Project copy completed:" -ForegroundColor Green
Write-Host $target -ForegroundColor Green
exit 0
