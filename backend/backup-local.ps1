param([Parameter(Mandatory)][string]$Destination, [switch]$Staging)

$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$backupPath = [IO.Path]::GetFullPath($Destination)
if (Test-Path -LiteralPath $backupPath) { throw "Backup destination already exists: $backupPath" }
if (-not (Test-Path -LiteralPath (Join-Path $repo '.env'))) { throw 'Generate the isolated local .env first.' }

$compose = @('--env-file', '.env', '-f', 'backend/compose.phase4.yml', '-f', 'backend/compose.phase4.runtime.yml')
if ($Staging) { $compose += @('-f', 'backend/compose.staging.yml') }
$expectedProject = if ($Staging) { 'codesmiths-phase5-staging' } else { 'codesmiths-phase4-local' }
$archiveImage = 'redis:7-alpine@sha256:7f7d30b7fdd09467bac58198a1f166dd69789d348d4fe859cccb20e0cf287fbe'
$volumeNames = @('postgres', 'redis', 'qdrant', 'neo4j_data', 'backend_data')
if ($Staging) { $volumeNames += @('caddy_data', 'caddy_config') }
Push-Location $repo
try {
    $project = (& docker compose @compose config --format json | ConvertFrom-Json).name
    if ($LASTEXITCODE -ne 0 -or $project -ne $expectedProject) { throw 'Refusing to back up an unexpected Compose project.' }
    foreach ($name in $volumeNames) {
        & docker volume inspect "${project}_$name" *> $null
        if ($LASTEXITCODE -ne 0) { throw "Required local volume is missing: $name" }
    }

    New-Item -ItemType Directory -Path $backupPath -ErrorAction Stop | Out-Null
    $stopped = $false
    try {
        & docker compose @compose stop
        if ($LASTEXITCODE -ne 0) { throw 'Could not stop the isolated stack.' }
        $stopped = $true
        $archives = @{}
        foreach ($name in $volumeNames) {
            $volume = "${project}_$name"
            $filename = "$name.tar.gz"
            & docker run --rm --mount "type=volume,source=$volume,target=/source,readonly" --mount "type=bind,source=$backupPath,target=/backup" $archiveImage sh -c "cd /source && tar -czf /backup/$filename ."
            if ($LASTEXITCODE -ne 0) { throw "Archive failed: $name" }
            $archives[$name] = (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $backupPath $filename)).Hash.ToLowerInvariant()
        }
        $manifest = [ordered]@{
            format = 1
            project = $project
            created_utc = (Get-Date).ToUniversalTime().ToString('o')
            git_commit = (& git rev-parse HEAD).Trim()
            archives = $archives
        }
        $manifest | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $backupPath 'manifest.json') -Encoding utf8
        Write-Output "Created cold local backup: $backupPath"
    }
    finally {
        if ($stopped) {
            & docker compose @compose up -d --wait
            if ($LASTEXITCODE -ne 0) { Write-Warning 'Local stack did not restart cleanly; inspect Docker Compose.' }
        }
    }
}
finally { Pop-Location }
