# SPDX-FileCopyrightText: 2026 ADADP AI LTD
# SPDX-License-Identifier: MIT
<#
.SYNOPSIS
  Smoke-tests a built installer: silent per-user install, freehand.exe --version, the background server (ping and
  shutdown), the desktop app's own smoke check, two ordinary starts of the app watched for console windows (a cmd
  window must never flash), then a silent uninstall. For CI runners and throwaway machines.
#>
[CmdletBinding()]
param([Parameter(Mandatory = $true)] [string] $Installer)
$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest
$Installer = (Resolve-Path $Installer).Path
$name = "Freehand (Unofficial Windows)"

function WaitProcess([string] $File, [string[]] $Arguments, [int] $Seconds, [hashtable] $Environment = @{}) {
  $info = New-Object System.Diagnostics.ProcessStartInfo $File
  foreach ($a in $Arguments) { [void]$info.ArgumentList.Add($a) }
  $info.UseShellExecute = $false
  foreach ($k in $Environment.Keys) { $info.Environment[$k] = $Environment[$k] }
  $p = [System.Diagnostics.Process]::Start($info)
  if (-not $p.WaitForExit($Seconds * 1000)) { $p.Kill($true); throw "$File timed out after $Seconds s" }
  return $p.ExitCode
}

Write-Host "==> Silent install: $Installer"
$code = WaitProcess $Installer @("/S", "/currentuser") 300
if ($code -ne 0) { throw "Installer exited with $code" }
$dgGuid = "48f36bc2-0bd7-5539-8d95-689049f322dc"
$dir = (Get-ItemProperty -LiteralPath "HKCU:\Software\$dgGuid" -Name InstallLocation).InstallLocation
$app = Get-Item -LiteralPath (Join-Path $dir "$name.exe")
$arp = Get-ItemProperty -LiteralPath "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\$dgGuid"
if ($arp.DisplayName -ne "Freehand DG" -or $arp.InstallLocation -ne $dir) { throw "DG registration does not match the installed payload" }
function DGProcesses([string] $ProcessName) {
  $path = if($ProcessName -eq "freehand") { Join-Path $dir "resources\freehand\freehand.exe" } else { $app.FullName }
  Get-Process -Name $ProcessName -ErrorAction SilentlyContinue | Where-Object { $_.Path -and $_.Path -eq $path }
}
Write-Host "Installed in $dir"
# A fresh per-user install defaults to the independent Freehand DG package directory.
$expected = Join-Path $env:LOCALAPPDATA "Programs\freehand-dg"
if ($dir -ne $expected) { throw "Fresh install went to $dir, expected $expected" }
Write-Host "Fresh install default folder: $dir"
foreach ($f in @("LICENSE.txt", "NOTICE-UNOFFICIAL.txt", "THIRD_PARTY_NOTICES.txt", "LICENSES.chromium.html",
                  "resources\app-update.yml", "resources\freehand\freehand.exe", "resources\app.asar")) {
  if (-not (Test-Path (Join-Path $dir $f))) { throw "Missing installed file: $f" }
}
# Check the actual installed license against the canonical combined MIT text.
$expectedLicense = [IO.File]::ReadAllText((Join-Path $PSScriptRoot "..\LICENSE")).Replace("`r`n", "`n")
$installedLicense = [IO.File]::ReadAllText((Join-Path $dir "LICENSE.txt")).Replace("`r`n", "`n")
if ($installedLicense -cne $expectedLicense) { throw "Installed combined MIT LICENSE.txt does not match source" }
$installedNotice = [IO.File]::ReadAllText((Join-Path $dir "NOTICE-UNOFFICIAL.txt")).Replace("`r`n", "`n")
$expectedNotice = [IO.File]::ReadAllText((Join-Path $PSScriptRoot "..\overlay\desktop\windows\NOTICE-UNOFFICIAL.txt")).Replace("`r`n", "`n")
if ($installedNotice -cne $expectedNotice) { throw "Installed attribution notice does not match source" }
Write-Host "Installed MIT notices for Microsoft and ADADP, optional visible credit, and third-party notice present."
# Help -> About Freehand and minimize to tray are in the app (the archive's header lists its files)
$asar = [System.IO.File]::ReadAllBytes((Join-Path $dir "resources\app.asar"))
$header = [System.Text.Encoding]::UTF8.GetString($asar, 0, [Math]::Min($asar.Length, 4MB))
foreach ($f in @('"about.js"', '"tray.js"', '"themes.js"', '"about.html"', '"boot.js"', '"palette.css"', '"updater.js"', '"updatewindow.js"', '"update.html"', '"startup.js"', '"whatsnew.js"', '"whatsnew.html"', '"releases.json"')) { if (-not $header.Contains($f)) { throw "app.asar lacks windows/$f" } }
$feed = Get-Content -Raw (Join-Path $dir "resources\app-update.yml")
if ($feed -notmatch "owner: adadp" -or $feed -notmatch "repo: freehand-dg") { throw "app-update.yml points elsewhere:`n$feed" }

$cli = Join-Path $dir "resources\freehand\freehand.exe"
$fhHome = Join-Path ($(if ($env:RUNNER_TEMP) { $env:RUNNER_TEMP } else { $env:TEMP })) "fh-smoke-home"
New-Item -ItemType Directory -Force -Path $fhHome | Out-Null
$env:FREEHAND_HOME = $fhHome

# Packaged evidence commands and the Evidence drawer files, on the installed app's own server.
function TestPackagedEvidence([string] $Cli, [string] $Label) {
  Write-Host "==> Packaged Delivery Guard evidence and Evidence drawer ($Label)"
  $proj = Join-Path $fhHome "evidence-project"
  New-Item -ItemType Directory -Force -Path (Join-Path $proj "tests"), (Join-Path $proj "src") | Out-Null
  [IO.File]::WriteAllText((Join-Path $proj "src/ids.py"), "def fmt(n):" + [char]10 + "    return str(n).zfill(4)" + [char]10)
  [IO.File]::WriteAllText((Join-Path $proj "tests/test_ids.py"), "from ids import fmt" + [char]10 + [char]10 + "def test_ids():" + [char]10 + "    assert fmt(42) == '0042'" + [char]10)
  git -C $proj init -q
  git -C $proj add .
  git -C $proj -c user.name=smoke -c user.email=smoke@example.com commit -q -m "sealed"
  Push-Location $proj
  try {
    $line = & $Cli web --background | Select-Object -First 1
    if ($LASTEXITCODE) { throw "freehand.exe web --background failed" }
    $server = $line | ConvertFrom-Json
    $url = [Uri]$server.url
    $token = ($server.url -split "token=")[1]
    $base = "$($url.Scheme)://$($url.Authority)"
    $py = Join-Path $PSScriptRoot "check-packaged-evidence.py"
    & uv run --no-project --python 3.12.10 python $py $base $token $proj $Label
    $rc = $LASTEXITCODE
    try { Invoke-RestMethod -Method Post -Uri "$base/api/shutdown" -Headers @{ Authorization = "Bearer $token" } -ContentType "application/json" -Body "{}" -TimeoutSec 20 | Out-Null } catch {}
    if ($rc) { throw "Packaged evidence checks failed ($Label)" }
  } finally { Pop-Location }
}

Write-Host "==> freehand.exe --version"
& $cli --version
if ($LASTEXITCODE) { throw "freehand.exe --version failed" }

Write-Host "==> Background server: start, ping, shutdown"
$line = & $cli web --background | Select-Object -First 1
if ($LASTEXITCODE) { throw "freehand.exe web --background failed" }
$server = $line | ConvertFrom-Json
$url = [Uri]$server.url
$token = ($server.url -split "token=")[1]
$base = "$($url.Scheme)://$($url.Authority)"
$ping = Invoke-RestMethod -Uri "$base/api/ping" -Headers @{ Authorization = "Bearer $token" } -TimeoutSec 20
Write-Host ("ping: " + ($ping | ConvertTo-Json -Compress))
try {
  Invoke-RestMethod -Method Post -Uri "$base/api/shutdown" -Headers @{ Authorization = "Bearer $token" } `
    -ContentType "application/json" -Body "{}" -TimeoutSec 20 | Out-Null
} catch { Write-Host "shutdown answered: $($_.Exception.Message)" }

Write-Host "==> freehand acp over real pipes, no console window"
$acpWork = Join-Path $fhHome "acp-work"
New-Item -ItemType Directory -Force -Path $acpWork | Out-Null
& node (Join-Path $PSScriptRoot "smoke-acp.js") $cli $fhHome $acpWork
if ($LASTEXITCODE) { throw "The freehand acp smoke test failed ($LASTEXITCODE)" }

Write-Host "==> Desktop app smoke check (FREEHAND_DESKTOP_SMOKE=1)"
$code = WaitProcess $app.FullName @() 180 @{ FREEHAND_DESKTOP_SMOKE = "1"; FREEHAND_HOME = $fhHome }
Write-Host "app smoke exit code: $code"
if ($code -ne 0) { throw "The desktop app's smoke check failed ($code)" }
TestPackagedEvidence $cli "clean install"
DGProcesses "freehand" | Stop-Process -Force -ErrorAction SilentlyContinue

# Started as a shortcut starts it, the app must not show a console window, neither while it starts a new background
# server (round 1) nor when it finds that one running (round 2). Watch-ConsoleWindows.ps1 sees a window that flashes.
Write-Host "==> No console window when the app starts"
$watch = Join-Path $PSScriptRoot "Watch-ConsoleWindows.ps1"
$watchLogs = Join-Path (Get-Location) "out\logs\console-watch"
foreach ($round in 1..2) {
  & $watch -File $app.FullName -Seconds 30 -OutDir (Join-Path $watchLogs "start-$round")
  $watched = $LASTEXITCODE
  DGProcesses $name | Stop-Process -Force -ErrorAction SilentlyContinue
  Start-Sleep -Seconds 2
  if ($watched -ne 0) { throw "A console window appeared while the app started (round $round)" }
}

# Minimize to tray on close is on by default: closing the window hides it and the app keeps running; starting the
# app again shows the window (the single-instance handoff); the one-time tray notice is recorded.
Write-Host "==> Closing the window hides it to the tray; starting again shows it"
function MainWindow([int] $Seconds) {
  $deadline = (Get-Date).AddSeconds($Seconds)
  do {
    $found = DGProcesses $name | Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1
    if ($found) { return $found }
    Start-Sleep -Milliseconds 500
  } while ((Get-Date) -lt $deadline)
  return $null
}
Start-Process -FilePath $app.FullName | Out-Null
$main = MainWindow 60
if (-not $main) { throw "The app's window did not appear" }
Start-Sleep -Seconds 3
[void]$main.CloseMainWindow()
Start-Sleep -Seconds 4
if (-not (DGProcesses $name)) { throw "Closing the window quit the app instead of hiding it to the tray" }
if (MainWindow 1) { throw "The window is still visible after closing it" }
$state = Get-Content -Raw (Join-Path $env:APPDATA "$name\state.json") | ConvertFrom-Json
if (-not $state.trayNoticeShown) { throw "The one-time tray notice was not recorded" }
Start-Process -FilePath $app.FullName | Out-Null
if (-not (MainWindow 30)) { throw "Starting the app again did not show its hidden window" }
Write-Host "Hidden to the tray, and shown again by a second start."
DGProcesses $name | Stop-Process -Force -ErrorAction SilentlyContinue

# Settings -> Skills, driven in the installed app through the DevTools protocol: Import… with the android-kotlin .zip
# (it must show the installer's preview), Import… with a binary file (refused), and Install… -> Choose a .zip… ->
# Install (the whole skill folder lands in FREEHAND_HOME\skills). File choosers are answered over the protocol.
Write-Host "==> Settings -> Skills: Import... and Install... with a .zip"
$debugPort = 9333
$env:SMOKE_SHOTS = Join-Path (Get-Location) "out\logs\skills-ui"
Start-Process -FilePath $app.FullName -ArgumentList "--remote-debugging-port=$debugPort" | Out-Null
if (-not (MainWindow 60)) { throw "The app's window did not appear" }
$fixture = Join-Path $PSScriptRoot "..\tests\fixtures\android-kotlin-skill.zip"
& node (Join-Path $PSScriptRoot "smoke-skills-ui.js") $debugPort $fixture $fhHome
$skillsUi = $LASTEXITCODE
# the same running app: Settings -> Freehand DG Manual opens the manual viewer, which must have drawn its diagrams offline
Write-Host "==> Help / Settings: the Freehand DG Manual viewer"
& node (Join-Path $PSScriptRoot "smoke-manual-ui.js") $debugPort
$manualUi = $LASTEXITCODE
# Hebrew: the page is switched to Hebrew and must read right to left, the shell must record it, the manual viewer must open
# dark with no light first and show the Hebrew manual right to left, About (a window of its own since 0.1.5-win.2) must
# open in Hebrew and close with Esc and Close, and the two added themes are pictured. Then the native menu bar and the About
# window are pictured (a desktop screenshot after keys sent to the window; the pictures are best effort, the checks are not).
Write-Host "==> Hebrew: page, manual viewer, application menu and About window"
$env:SMOKE_SHOTS = Join-Path (Get-Location) "out\logs\hebrew-ui"
New-Item -ItemType Directory -Force -Path $env:SMOKE_SHOTS | Out-Null
& node (Join-Path $PSScriptRoot "smoke-hebrew-ui.js") $debugPort (Join-Path $env:APPDATA "$name\state.json")
$hebrewUi = $LASTEXITCODE
try {
  Add-Type -AssemblyName System.Windows.Forms, System.Drawing
  Add-Type -Namespace Win -Name Native -MemberDefinition '[DllImport("user32.dll")] public static extern bool SetForegroundWindow(System.IntPtr h); [DllImport("user32.dll")] public static extern bool ShowWindow(System.IntPtr h, int n);'
  function DesktopShot([string] $file) {
    $b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
    $bmp = New-Object System.Drawing.Bitmap $b.Width, $b.Height
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, $b.Size)
    $bmp.Save((Join-Path $env:SMOKE_SHOTS $file)); $g.Dispose(); $bmp.Dispose()
  }
  $mainWin = DGProcesses $name | Where-Object { $_.MainWindowTitle -eq "Freehand DG" } | Select-Object -First 1
  if (-not $mainWin) { $mainWin = MainWindow 10 }
  [void][Win.Native]::ShowWindow($mainWin.MainWindowHandle, 9)
  [void][Win.Native]::SetForegroundWindow($mainWin.MainWindowHandle)
  Start-Sleep -Seconds 2
  [System.Windows.Forms.SendKeys]::SendWait("%"); Start-Sleep -Milliseconds 700
  [System.Windows.Forms.SendKeys]::SendWait("{DOWN}"); Start-Sleep -Seconds 1
  DesktopShot "hebrew-menu-file.png"
  [System.Windows.Forms.SendKeys]::SendWait("{ESC}{ESC}"); Start-Sleep -Milliseconds 500
  [System.Windows.Forms.SendKeys]::SendWait("%"); Start-Sleep -Milliseconds 500
  foreach ($i in 1..4) { [System.Windows.Forms.SendKeys]::SendWait("{RIGHT}"); Start-Sleep -Milliseconds 300 }
  [System.Windows.Forms.SendKeys]::SendWait("{DOWN}"); Start-Sleep -Seconds 1
  DesktopShot "hebrew-menu-help.png"
  foreach ($i in 1..4) { [System.Windows.Forms.SendKeys]::SendWait("{DOWN}"); Start-Sleep -Milliseconds 300 }
  [System.Windows.Forms.SendKeys]::SendWait("{DOWN}"); Start-Sleep -Milliseconds 300
  DesktopShot "hebrew-menu-help-about.png"
  [System.Windows.Forms.SendKeys]::SendWait("{ENTER}"); Start-Sleep -Seconds 3
  DesktopShot "hebrew-about.png"
  [System.Windows.Forms.SendKeys]::SendWait("{ESC}"); Start-Sleep -Seconds 1
} catch { Write-Host "No desktop pictures of the Hebrew menu and About window: $($_.Exception.Message)" }
DGProcesses $name | Stop-Process -Force -ErrorAction SilentlyContinue
DGProcesses "freehand" | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2
if ($hebrewUi -ne 0) { throw "The Hebrew UI smoke test failed ($hebrewUi)" }
if ($skillsUi -ne 0) { throw "The Settings -> Skills smoke test failed ($skillsUi)" }
if ($manualUi -ne 0) { throw "The Freehand DG Manual smoke test failed ($manualUi)" }

# The app started the way an update leaves it. Settings -> General -> Startup is put in state.json (maximized, then full screen,
# then neither) together with an earlier recorded version, so What's new opens by itself on the first launch; its box (off
# every time it opens) is ticked once, which must bring it back at the next launch, and unticked, which must not.
Write-Host "==> Start maximized, start in full screen, and What's new after an update"
$stateFile = Join-Path $env:APPDATA "$name\state.json"
$env:SMOKE_SHOTS = Join-Path (Get-Location) "out\logs\startup-ui"
New-Item -ItemType Directory -Force -Path $env:SMOKE_SHOTS | Out-Null
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
Add-Type -Namespace Win2 -Name Native -MemberDefinition '[DllImport("user32.dll")] public static extern bool IsZoomed(System.IntPtr h);'
function StartupRun([string] $Mode, [string] $Language, [bool] $FromEarlier, [string] $Expect, [string] $Tick) {
  $s = Get-Content -Raw $stateFile | ConvertFrom-Json -AsHashtable
  $s["startup"] = @{ maximized = ($Mode -eq "maximized"); fullscreen = ($Mode -eq "fullscreen") }
  $s["language"] = $Language
  if ($FromEarlier) { $s["whatsNew"] = @{ lastSeen = "0.1.5-win.3"; showNextLaunch = $false } }
  [System.IO.File]::WriteAllText($stateFile, ($s | ConvertTo-Json -Depth 8), (New-Object System.Text.UTF8Encoding $false))
  $port = 9334
  Start-Process -FilePath $app.FullName -ArgumentList "--remote-debugging-port=$port" | Out-Null
  $window = $null
  for ($i = 0; $i -lt 90 -and -not $window; $i++) {
    $window = DGProcesses $name | Where-Object { $_.MainWindowTitle -eq "Freehand DG" } | Select-Object -First 1
    if (-not $window) { Start-Sleep -Milliseconds 500 }
  }
  if (-not $window) { throw "The app's window did not appear ($Mode)" }
  Start-Sleep -Seconds 5
  $zoomed = if ([Win2.Native]::IsZoomed($window.MainWindowHandle)) { "1" } else { "0" }
  try {
    $b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
    $bmp = New-Object System.Drawing.Bitmap $b.Width, $b.Height
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, $b.Size)
    $bmp.Save((Join-Path $env:SMOKE_SHOTS "desktop-$Mode-$Language-$Expect.png")); $g.Dispose(); $bmp.Dispose()
  } catch { Write-Host "No desktop picture: $($_.Exception.Message)" }
  & node (Join-Path $PSScriptRoot "smoke-startup.js") $port $Mode $zoomed $stateFile $Expect $Tick | Out-Host
  $code = $LASTEXITCODE
  DGProcesses $name | Stop-Process -Force -ErrorAction SilentlyContinue
  DGProcesses "freehand" | Stop-Process -Force -ErrorAction SilentlyContinue
  Start-Sleep -Seconds 3
  return $code
}
$startupFailed = 0
# 1: maximized, What's new opens (the box is left off) and is not asked for again
# 2: full screen, What's new opens, the box is ticked
# 3: no option, Hebrew: What's new comes back because of the box; it is closed with the box off
# 4: nothing is shown any more
foreach ($run in @(@("maximized", "he", $true, "1", "0"), @("fullscreen", "he", $true, "1", "1"), @("normal", "he", $false, "1", "0"), @("normal", "he", $false, "0", "0"))) {
  Write-Host "--- start: $($run[0]), $($run[1]), What's new expected: $($run[3]), box ticked: $($run[4])"
  if ((StartupRun $run[0] $run[1] $run[2] $run[3] $run[4]) -ne 0) { $startupFailed = 1 }
}

if ($startupFailed) { throw "The startup options / What's new smoke test failed" }

Write-Host "==> Silent uninstall"
$uninstaller = Get-ChildItem $dir -Filter "Uninstall*.exe" | Select-Object -First 1
# Prove an active detached DG service blocks uninstall before any payload or registration changes.
$line = & $cli web --background | Select-Object -First 1
if ($LASTEXITCODE) { throw "Could not start detached DG test backend" }
$server = $line | ConvertFrom-Json
$url = [Uri]$server.url
$token = ($server.url -split "token=")[1]
$base = "$($url.Scheme)://$($url.Authority)"
$beforeHash = (Get-FileHash -LiteralPath $cli -Algorithm SHA256).Hash
$beforeAppHash = (Get-FileHash -LiteralPath $app.FullName -Algorithm SHA256).Hash
$beforePing = Invoke-RestMethod -Uri "$base/api/ping" -Headers @{ Authorization = "Bearer $token" } -TimeoutSec 20
$installKey = "HKCU:\Software\$dgGuid"
$arpKey = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\$dgGuid"
$beforeInstall = (Get-ItemProperty -LiteralPath $installKey).InstallLocation
$beforeArp = (Get-ItemProperty -LiteralPath $arpKey).InstallLocation
$blocked = WaitProcess $uninstaller.FullName @("/S", "/currentuser") 30
# NSIS relaunches the uninstaller in a temporary child; the launcher can return 0 even when the child refuses.
# Wait beyond the 10-second process check and require actual persistence of files, both registrations and backend.
Start-Sleep -Seconds 15
$afterPing = Invoke-RestMethod -Uri "$base/api/ping" -Headers @{ Authorization = "Bearer $token" } -TimeoutSec 20
if ($blocked -notin @(0,2) -or -not (Test-Path -LiteralPath $app.FullName) -or
    (Get-FileHash -LiteralPath $cli -Algorithm SHA256).Hash -ne $beforeHash -or
    (Get-FileHash -LiteralPath $app.FullName -Algorithm SHA256).Hash -ne $beforeAppHash -or
    -not (Test-Path -LiteralPath $installKey) -or -not (Test-Path -LiteralPath $arpKey) -or
    (Get-ItemProperty -LiteralPath $installKey).InstallLocation -ne $beforeInstall -or
    (Get-ItemProperty -LiteralPath $arpKey).InstallLocation -ne $beforeArp -or
    $afterPing.pid -ne $beforePing.pid -or -not (DGProcesses "freehand")) { throw "Running DG service did not safely block uninstall" }
Write-Host "Busy refusal verified by payload hashes, registrations and same live backend (launcher exit $blocked)."
Invoke-RestMethod -Method Post -Uri "$base/api/shutdown" -Headers @{ Authorization = "Bearer $token" } -ContentType "application/json" -Body "{}" -TimeoutSec 20 | Out-Null
$deadline = (Get-Date).AddSeconds(20)
while ((DGProcesses "freehand") -and (Get-Date) -lt $deadline) { Start-Sleep -Milliseconds 250 }
if (DGProcesses "freehand") { throw "Detached DG test backend did not shut down" }
$code = WaitProcess $uninstaller.FullName @("/S", "/currentuser") 300
if ($code -ne 0) { throw "Uninstall failed ($code)" }
$deadline = (Get-Date).AddSeconds(90)
while (((Test-Path -LiteralPath $dir) -or (Test-Path -LiteralPath $installKey) -or (Test-Path -LiteralPath $arpKey)) -and (Get-Date) -lt $deadline) {
  Start-Sleep -Seconds 1
}
if (Test-Path -LiteralPath $dir) { throw "Uninstall left the installation directory behind ($code)" }
$dgGuid = "48f36bc2-0bd7-5539-8d95-689049f322dc"
foreach ($key in @("HKCU:\Software\$dgGuid", "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\$dgGuid")) {
  if (Test-Path -LiteralPath $key) { throw "Uninstall left DG registration: $key" }
}
Write-Host "Smoke test passed."
