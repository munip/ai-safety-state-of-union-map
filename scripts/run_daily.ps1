param(
    [string[]]$Judge = @("nvidia/nvidia/nemotron-3.5-lightning-30b-a3b", "groq/qwen/qwen3.8-27b"),
    [ValidateRange(1, 100)]
    [int]$ScoringLimit = 10,
    [ValidateRange(1, 50)]
    [int]$ClassificationLimit = 10,
    [ValidateRange(1, 50)]
    [int]$RelationshipLimit = 10,
    [string]$Classifier = "groq/openai/gpt-oss-120b",
    [switch]$SkipScoring,
    [switch]$SkipClassification,
    [switch]$SkipRelationships
)

$ErrorActionPreference = "Stop"

$root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$python = Join-Path $root ".venv\Scripts\python.exe"
$runDate = Get-Date -Format "yyyy-MM-dd"
$logDirectory = Join-Path $root "logs"
$logPath = Join-Path $logDirectory ("daily-" + $runDate + ".log")

if (-not (Test-Path $python)) {
    Write-Error "Project Python environment not found at $python. Install the project first."
    exit 1
}

if (-not (Test-Path $logDirectory)) {
    New-Item -ItemType Directory -Path $logDirectory | Out-Null
}

Start-Transcript -Path $logPath -Append | Out-Null
$scanExitCode = 1
$scoreExitCode = 0
$classificationExitCode = 0
$relationshipExitCode = 0
$reportExitCode = 1
$baselineReportExitCode = 1
$healthExitCode = 1
try {
    Push-Location $root
    try {
        & $python -m ai_safety_map.cli scan
        $scanExitCode = $LASTEXITCODE
        if ($scanExitCode -eq 0) {
            if (-not $SkipClassification) {
                & $python -m ai_safety_map.cli classify-pending `
                    --model $Classifier `
                    --limit "$ClassificationLimit"
                $classificationExitCode = $LASTEXITCODE
            }
            if (-not $SkipRelationships) {
                & $python -m ai_safety_map.cli extract-relationships `
                    --model $Classifier `
                    --limit "$RelationshipLimit"
                $relationshipExitCode = $LASTEXITCODE
            }
            if (-not $SkipScoring) {
                $scoreArguments = @("score-pending", "--limit", "$ScoringLimit")
                foreach ($judgeSpec in $Judge) {
                    $scoreArguments += @("--judge", $judgeSpec)
                }
                & $python -m ai_safety_map.cli @scoreArguments
                $scoreExitCode = $LASTEXITCODE
            }
        }
        & $python -m ai_safety_map.cli report `
            --output docs/reports/latest.md `
            --dated-output ("docs/reports/" + $runDate + ".md")
        $reportExitCode = $LASTEXITCODE
        & $python -m ai_safety_map.cli baseline-report `
            --output docs/reports/baseline.md `
            --dated-output ("docs/reports/" + $runDate + "-baseline.md") `
            --explorer-output ("docs/reports/" + $runDate + "-baseline-explorer.html")
        $baselineReportExitCode = $LASTEXITCODE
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

if ($scanExitCode -ne 0 -or $classificationExitCode -ne 0 -or $relationshipExitCode -ne 0 -or $scoreExitCode -ne 0 -or $reportExitCode -ne 0 -or $baselineReportExitCode -ne 0 -or $healthExitCode -ne 0) {
    exit 1
}
exit 0
