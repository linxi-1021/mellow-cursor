param()
$ErrorActionPreference = 'Stop'
$projectDir = $PSScriptRoot
$root = Split-Path $projectDir -Parent
$exe  = Join-Path $root 'build\MellowCursor\MellowCursor.exe'
$demo = Join-Path $root 'build\DesktopDemo.exe'
$meta = Join-Path $root 'build\desktop-demo-rec.json'

foreach ($s in @('', '.start', '.finished', '.stop')) {
    $p = "$meta$s"
    if (Test-Path -LiteralPath $p) { Remove-Item -LiteralPath $p -Force }
}

# 1. Apply rose medium in the tray so the whole recording shows MellowCursor cursors.
Start-Process -FilePath $exe -ArgumentList '--quiet --theme rose --size medium'
Start-Sleep -Seconds 3

# 2. Launch the interaction harness; it writes the capture bounds on first show.
Start-Process -FilePath $demo -ArgumentList "`"$exe`" `"$meta`""

# 3. Wait for the harness to publish its capture bounds.
for ($i = 0; $i -lt 50 -and -not (Test-Path -LiteralPath $meta); $i++) { Start-Sleep -Milliseconds 200 }
if (-not (Test-Path -LiteralPath $meta)) { Write-Error 'DesktopDemo did not publish capture bounds'; exit 1 }
Write-Output ("META_READY: " + (Get-Content -LiteralPath $meta -Raw))

# 4. Bring the demo window to the foreground so the harness keeps driving the mouse.
(New-Object -ComObject WScript.Shell).AppActivate('Windows desktop demonstration') | Out-Null
Start-Sleep -Seconds 1

# 5. Record, convert the GIF and poster, and verify all 13 native roles were covered.
& python (Join-Path $projectDir 'record_desktop_demo.py') --bounds $meta
exit $LASTEXITCODE
