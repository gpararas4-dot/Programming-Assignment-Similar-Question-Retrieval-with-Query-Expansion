$ErrorActionPreference = "Stop"

$projectDir = Split-Path -Parent $PSScriptRoot
$zipPath = Join-Path $projectDir "elasticsearch-9.5.1-windows-x86_64.zip"
$extractDir = Join-Path $projectDir "elasticsearch-9.5.1"

if (-not (Test-Path $zipPath)) {
    throw "Missing $zipPath"
}

if (-not (Test-Path $extractDir)) {
    Expand-Archive -LiteralPath $zipPath -DestinationPath $projectDir -Force
}

$configPath = Join-Path $extractDir "config\elasticsearch.yml"
@"
cluster.name: ir2026-cluster
node.name: ir2026-node
network.host: 127.0.0.1
http.port: 9200
discovery.type: single-node
xpack.security.enabled: false
"@ | Set-Content -Encoding ascii $configPath

$bat = Join-Path $extractDir "bin\elasticsearch.bat"
& $bat
