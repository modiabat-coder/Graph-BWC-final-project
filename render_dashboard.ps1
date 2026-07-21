param(
    [switch]$CleanupOnly
)

$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

$projectPythonPackages = Join-Path $PSScriptRoot ".venv\Lib\site-packages"
$bundledPython = "C:\Users\ASUS\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
$projectQuarto = Join-Path $PSScriptRoot ".venv\Lib\site-packages\quarto_cli\bin\quarto.exe"

function Remove-GeneratedNotebookFiles {
    $projectRoot = [System.IO.Path]::GetFullPath($PSScriptRoot)
    $projectPrefix = $projectRoot.TrimEnd("\") + "\"

    Get-ChildItem -LiteralPath $projectRoot -File -Filter "dashboard.quarto_ipynb*" |
        ForEach-Object {
            $candidate = [System.IO.Path]::GetFullPath($_.FullName)
            if (-not $candidate.StartsWith(
                $projectPrefix,
                [System.StringComparison]::OrdinalIgnoreCase
            )) {
                throw "Refusing to remove a file outside the project: $candidate"
            }
            Remove-Item -LiteralPath $candidate -Force
    }
}

if ($CleanupOnly) {
    Remove-GeneratedNotebookFiles
    exit 0
}

if (Test-Path $bundledPython) {
    $env:QUARTO_PYTHON = $bundledPython
}

if (Test-Path $projectPythonPackages) {
    $env:PYTHONPATH = $projectPythonPackages
}

Remove-GeneratedNotebookFiles

Write-Host "Rendering dashboard.qmd as a Quarto dashboard..."
try {
    if (Test-Path $projectQuarto) {
        & $projectQuarto render dashboard.qmd
    } else {
        quarto render dashboard.qmd
    }

    if ($LASTEXITCODE -ne 0) {
        throw "Quarto render failed with exit code $LASTEXITCODE."
    }
} finally {
    Remove-GeneratedNotebookFiles
}

if (-not (Test-Path "dashboard.html")) {
    throw "Quarto completed without creating dashboard.html."
}

$html = Get-Content -Path "dashboard.html" -Raw

if ($html -notmatch "quarto-dashboard") {
    Write-Host ""
    Write-Host "WARNING: dashboard.html was not rendered as a Quarto Dashboard." -ForegroundColor Yellow
    Write-Host "Make sure you rendered dashboard.qmd, not dashboard.quarto_ipynb or any dashboard.quarto_ipynb_* file." -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "Done. dashboard.html is a Quarto Dashboard." -ForegroundColor Green
Write-Host "Open dashboard.html or run: quarto preview dashboard.qmd" -ForegroundColor Green
