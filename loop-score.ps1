$database = "data/state.db"
$taxonomy = "data/taxonomy.json"
$limit = 5
$judge1 = "nvidia/nvidia/nemotron-3.5-super-vl-120b-a12b"
$judge2 = "nvidia/poolside/laguna-xs-2.1"

$iteration = 1

while ($true) {
    Write-Host "Running scoring batch #$iteration with limit $limit..."

    # Start timer
    $start = Get-Date

    # Retry the existing failures once; later batches process pending rows only.
    $arguments = @(
        "score-pending",
        "--database", $database,
        "--taxonomy", $taxonomy,
        "--limit", $limit,
        "--judge", $judge1,
        "--judge", $judge2
    )
    if ($iteration -eq 1) {
        $arguments += "--retry-failed"
    }
    $output = & ai-safety-map @arguments

    # End timer
    $end = Get-Date
    $duration = $end - $start

    # Parse JSON
    $result = $output | ConvertFrom-Json

    # Extract counts
    $attempted = $result.attempted
    $scoredCount = $result.scored.Count
    $failedCount = $result.failed.Count
    $pending = $result.pending
    $skipped = $result.skipped

    Write-Host "Batch #$iteration results:"
    Write-Host "  attempted:     $attempted"
    Write-Host "  scored:        $scoredCount"
    Write-Host "  failed:        $failedCount"
    Write-Host "  skipped:       $skipped"
    Write-Host "  pending:       $pending"
    Write-Host "  execution time: $($duration.ToString())"
    Write-Host ""

    # Stop condition:
    # When attempted = 0 AND pending = 0, nothing left to score
    if ($attempted -eq 0 -and $pending -eq 0) {
        Write-Host "No more items to score. Exiting."
        break
    }

    # Each CLI invocation is a new process, so leave room for its in-memory
    # provider rate limiter to reset without bunching requests at batch edges.
    Start-Sleep -Seconds 7
    $iteration++
}