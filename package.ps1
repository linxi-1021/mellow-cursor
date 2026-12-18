param([switch]$SkipAssets)
$ErrorActionPreference = 'Stop'
& (Join-Path $PSScriptRoot 'build.ps1') -SkipAssets:$SkipAssets
$packageDir = Join-Path $PSScriptRoot 'build\MellowCursor'
$distDir = Join-Path $PSScriptRoot 'dist'
New-Item -ItemType Directory -Path $distDir -Force | Out-Null
$archive = Join-Path $distDir 'MellowCursor-v0.1.0-Windows.zip'
Compress-Archive -LiteralPath $packageDir -DestinationPath $archive -Force
$hash = (Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash.ToLowerInvariant()
"$hash  $([IO.Path]::GetFileName($archive))" | Set-Content -LiteralPath (Join-Path $distDir 'SHA256SUMS.txt') -Encoding ASCII
Write-Output $archive
