param([switch]$SkipAssets)
$ErrorActionPreference = 'Stop'
$projectDir = $PSScriptRoot
$outputDir = Join-Path $projectDir 'build\MellowCursor'
New-Item -ItemType Directory -Path $outputDir -Force | Out-Null
if (-not $SkipAssets) {
    python (Join-Path $projectDir 'tools\build_assets.py') --output (Join-Path $outputDir 'themes')
    if ($LASTEXITCODE -ne 0) { throw 'Asset generation failed' }
}
$compiler = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
if (-not (Test-Path -LiteralPath $compiler)) { $compiler = Join-Path $env:WINDIR 'Microsoft.NET\Framework\v4.0.30319\csc.exe' }
$sources = @(Get-ChildItem -LiteralPath (Join-Path $projectDir 'src') -Filter '*.cs' | ForEach-Object FullName)
& $compiler /nologo /target:winexe /platform:anycpu /codepage:65001 /optimize+ "/win32manifest:$projectDir\src\app.manifest" "/win32icon:$projectDir\docs\mellow.ico" "/out:$outputDir\MellowCursor.exe" /reference:System.Drawing.dll /reference:System.Windows.Forms.dll /reference:System.Web.Extensions.dll @sources
if ($LASTEXITCODE -ne 0) { throw 'Compilation failed' }
Copy-Item -LiteralPath (Join-Path $projectDir 'README.md'),(Join-Path $projectDir 'LICENSE') -Destination $outputDir
$packageDocs = Join-Path $outputDir 'docs'
New-Item -ItemType Directory -Path $packageDocs -Force | Out-Null
Get-ChildItem -LiteralPath (Join-Path $projectDir 'docs') -File | Where-Object { $_.Extension -in '.png','.gif','.mp4' } | ForEach-Object { Copy-Item -LiteralPath $_.FullName -Destination $packageDocs }
Write-Output "Built: $outputDir"
