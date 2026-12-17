param([Parameter(Mandatory)][string]$Source, [switch]$Staging)

$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$backupPath = (Resolve-Path -LiteralPath $Source).Path
$manifestPath = Join-Path $backupPath 'manifest.json'
if (-not (Test-Path -LiteralPath $manifestPath)) { throw 'Backup manifest is missing.' }
$manifest = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
$expectedProject = if ($Staging) { 'codesmiths-phase5-staging' } else { 'codesmiths-phase4-local' }
if ($manifest.format -ne 1 -or $manifest.project -ne $expectedProject) { throw 'Unsupported local backup manifest.' }

$archiveImage = 'redis:7-alpine@sha256:7f7d30b7fdd09467bac58198a1f166dd69789d348d4fe859cccb20e0cf287fbe'
$project = if ($Staging) { 'codesmiths-phase5-staging-restore' } else { 'codesmiths-phase5-restore' }
$volumeNames = @('postgres', 'redis', 'qdrant', 'neo4j_data', 'backend_data')
if ($Staging) { $volumeNames += @('caddy_data', 'caddy_config') }
$existingVolumes = @(& docker volume ls --format '{{.Name}}')
if ($LASTEXITCODE -ne 0) { throw 'Could not inspect Docker volumes.' }
foreach ($name in $volumeNames) {
    $archive = Join-Path $backupPath "$name.tar.gz"
    if (-not (Test-Path -LiteralPath $archive)) { throw "Backup archive is missing: $name" }
    $expected = $manifest.archives.$name
    $actual = (Get-FileHash -Algorithm SHA256 -LiteralPath $archive).Hash.ToLowerInvariant()
    if (-not $expected -or $actual -ne $expected) { throw "Backup archive checksum failed: $name" }
    if ($existingVolumes -contains "${project}_$name") { throw "Restore volume already exists; refusing to overwrite: ${project}_$name" }
}

foreach ($name in $volumeNames) {
    $volume = "${project}_$name"
    & docker volume create $volume > $null
    if ($LASTEXITCODE -ne 0) { throw "Could not create restore volume: $name" }
    & docker run --rm --mount "type=volume,source=$volume,target=/restore" --mount "type=bind,source=$backupPath,target=/backup,readonly" $archiveImage sh -c "cd /restore && tar -xzf /backup/$name.tar.gz"
    if ($LASTEXITCODE -ne 0) { throw "Restore failed: $name; inspect the new disposable volumes before retrying." }
}
Write-Output "Restored to new, unpublished local volumes for project $project."
if ($Staging) {
    Write-Output 'Start with backend/compose.staging.yml and backend/compose.staging-restore.yml after verifying ignored secrets are available.'
} else {
    Write-Output 'Start with backend/compose.restore.yml after verifying the original local .env is still available.'
}
