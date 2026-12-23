$ErrorActionPreference = "Stop"

$root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$python = Join-Path $root ".venv\Scripts\python.exe"
$logDirectory = Join-Path $root "logs"
$logPath = Join-Path $logDirectory ("daily-" + (Get-Date -Format "yyyy-MM-dd") + ".log")

if (-not (Test-Path $python)) {
    Write-Error "Project Python environment not found at $python. Install the project first."
    exit 1
}

if (-not (Test-Path $logDirectory)) {
    New-Item -ItemType Directory -Path $logDirectory | Out-Null
}

Start-Transcript -Path $logPath -Append | Out-Null
$scanExitCode = 1
$reportExitCode = 1
$healthExitCode = 1
try {
    Push-Location $root
    try {
        & $python -m ai_safety_map.cli scan
        $scanExitCode = $LASTEXITCODE
        & $python -m ai_safety_map.cli report
        $reportExitCode = $LASTEXITCODE
        & $python -m ai_safety_map.cli health
        $healthExitCode = $LASTEXITCODE
    }
    finally {
        Pop-Location
    }
}
catch {
    Write-Error $_
}
finally {
    Stop-Transcript | Out-Null
}

if ($scanExitCode -ne 0 -or $reportExitCode -ne 0 -or $healthExitCode -ne 0) {
    exit 1
}
exit 0
