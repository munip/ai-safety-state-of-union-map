$database = "data/state.db"
$taxonomy = "data/taxonomy.json"
$model = "nvidia/nvidia/nemotron-3.5-super-vl-120b-a12b"
$limit = 10

$iteration = 1

while ($true) {
    Write-Host "Running batch #$iteration with limit $limit..."

    # Start timer
    $start = Get-Date

    # Run the command and capture JSON output
    $output = ai-safety-map classify-pending `
        --database $database `
        --taxonomy $taxonomy `
        --model $model `
        --limit $limit --workers 5

    # End timer
    $end = Get-Date
    $duration = $end - $start

    # Convert JSON to object
    $result = $output | ConvertFrom-Json

    Write-Host "Batch #$iteration results:"
    Write-Host "  queued:            $($result.queued)"
    Write-Host "  classified:        $($result.classified)"
    Write-Host "  failed:            $($result.failed)"
    Write-Host "  unclassified:      $($result.unclassified)"
    Write-Host "  novel_suggestions: $($result.novel_suggestions)"
    Write-Host "  duration:          $duration"
    Write-Host ""

    # Stop condition: ALL values are zero
    if (
        $result.queued -eq 0 -and
        $result.classified -eq 0 -and
        $result.failed -eq 0 -and
        $result.unclassified -eq 0 -and
        $result.novel_suggestions -eq 0
    ) {
        Write-Host "No more items to classify. Exiting."
        break
    }

    $iteration++
}

