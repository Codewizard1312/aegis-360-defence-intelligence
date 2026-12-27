param(
  [string]$WorkbookPath = "tableau\AEGIS_360_FINAL_POLISHED.twbx",
  [string]$OutScreenshot = "screenshots\tableau\01_global_strategic_command_live.png",
  [int]$TimeoutSeconds = 90
)
$ErrorActionPreference = "Stop"
$fullWb = (Resolve-Path $WorkbookPath).Path
$tabExe = "C:\Program Files\Tableau\Tableau 2026.2\bin\tableau.exe"
$logDir = Join-Path ([Environment]::GetFolderPath("MyDocuments")) "My Tableau Repository\Logs"
$logFile = Join-Path $logDir "log.txt"

# 1. Check existing Tableau processes
$existing = Get-Process tableau -ErrorAction SilentlyContinue
if ($existing) {
  Write-Host "[WARN] Existing Tableau process detected (PID=$($existing.Id -join ',')). Will NOT terminate it."
}

# Record log byte offset before launch
$preLogSize = if (Test-Path $logFile) { (Get-Item $logFile).Length } else { 0 }
$preLogTime = if (Test-Path $logFile) { (Get-Item $logFile).LastWriteTimeUtc } else { [datetime]::MinValue }
Write-Host "[INFO] Launching Tableau Desktop 2026.2 with: $fullWb"
$t0 = Get-Date
$proc = Start-Process -FilePath $tabExe -ArgumentList "`"$fullWb`"" -PassThru
Write-Host "[INFO] Launched PID=$($proc.Id)"

# Wait boundedly for workbook window title to settle (max TimeoutSeconds)
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
$deadline = (Get-Date).AddSeconds($TimeoutSeconds)
$loadedTitle = ""
$seenTitles = @()
while ((Get-Date) -lt $deadline) {
  Start-Sleep -Seconds 3
  if ($proc.HasExited) {
    Write-Host "[ERROR] Tableau exited prematurely with code $($proc.ExitCode)"
    break
  }
  $proc.Refresh()
  $title = $proc.MainWindowTitle
  if ($title -and ($seenTitles -notcontains $title)) {
    $seenTitles += $title
    $elapsed = [math]::Round(((Get-Date) - $t0).TotalSeconds, 1)
    Write-Host "[INFO] t=${elapsed}s WindowTitle: $title"
  }
  if ($title -like "*AEGIS_360_FINAL_POLISHED*" -or $title -like "*Tableau - *") {
    $loadedTitle = $title
    # Wait a few extra seconds for Mapbox tiles & charts to finish rendering
    Start-Sleep -Seconds 10
    break
  }
}

$elapsed = [math]::Round(((Get-Date) - $t0).TotalSeconds, 1)
Write-Host "[INFO] Wait finished at t=${elapsed}s | FinalTitle='$loadedTitle' | Alive=$(-not $proc.HasExited)"

# Inspect new log entries for errors/assertions/exceptions
$newErrs = @()
if (Test-Path $logFile) {
  $curItem = Get-Item $logFile
  if ($curItem.LastWriteTimeUtc -ge $preLogTime -and $curItem.Length -gt 0) {
    $fs = [System.IO.File]::Open($logFile, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Read, [System.IO.FileShare]::ReadWrite)
    try {
      $startPos = if ($curItem.Length -ge $preLogSize) { $preLogSize } else { 0 }
      [void]$fs.Seek($startPos, [System.IO.SeekOrigin]::Begin)
      $sr = New-Object System.IO.StreamReader($fs)
      $chunk = $sr.ReadToEnd()
      $sr.Close()
    } finally {
      $fs.Close()
    }
    foreach ($ln in ($chunk -split "`n")) {
      if ($ln -match '"sev":"(error|fatal)"' -or $ln -match 'detailed-error-msg' -or $ln -match 'AssertionFailed' -or $ln -match 'TableauException') {
        $short = if ($ln.Length -gt 350) { $ln.Substring(0, 350) } else { $ln }
        $newErrs += $short
      }
    }
  }
}
Write-Host "[INFO] New error/exception log lines: $($newErrs.Count)"
$newErrs | Select-Object -First 15 | ForEach-Object { Write-Host "  [LOG] $_" }

# Capture full screen screenshot if Tableau is alive
New-Item -ItemType Directory -Force -Path (Split-Path $OutScreenshot) | Out-Null
try {
  $bounds = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
  $bmp = New-Object System.Drawing.Bitmap $bounds.Width, $bounds.Height
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.CopyFromScreen($bounds.Location, [System.Drawing.Point]::Empty, $bounds.Size)
  $bmp.Save((Join-Path (Get-Location) $OutScreenshot), [System.Drawing.Imaging.ImageFormat]::Png)
  $g.Dispose(); $bmp.Dispose()
  Write-Host "[OK] Captured screenshot: $OutScreenshot ($($bounds.Width)x$($bounds.Height))"
} catch {
  Write-Host "[WARN] Screenshot capture failed: $($_.Exception.Message)"
}

# Report working set memory of Tableau process
if (-not $proc.HasExited) {
  $proc.Refresh()
  $mb = [math]::Round($proc.WorkingSet64 / 1MB, 1)
  Write-Host "[INFO] Tableau WorkingSet: $mb MB | PID=$($proc.Id)"
}
