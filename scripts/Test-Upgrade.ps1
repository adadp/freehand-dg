# SPDX-FileCopyrightText: 2026 ADADP AI LTD
# SPDX-License-Identifier: MIT
<#
.SYNOPSIS
  Upgrade check: silently installs the previous published release (its Setup file has the earlier name), then silently
  installs the newly built Freehand-DG-Windows-<version>-x64-Setup.exe over it, and checks that the upgraded app is the
  new version, stays in the same folder, and runs the packaged evidence commands and Evidence drawer files. Then a
  silent uninstall.
#>
[CmdletBinding()]
param(
  [Parameter(Mandatory = $true)] [string] $PreviousInstaller,
  [Parameter(Mandatory = $true)] [string] $Installer,
  [Parameter(Mandatory = $true)] [string] $Version,
  # Label of the previous release, for the log and the separate test home (for example 0.1.6-win.3 or 0.1.6-win.2).
  [string] $PreviousVersion = "previous"
)
$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest
$PreviousInstaller = (Resolve-Path $PreviousInstaller).Path
$Installer = (Resolve-Path $Installer).Path
$name = "Freehand (Unofficial Windows)"
Write-Host "==> Upgrade check: $PreviousVersion -> $Version (manual in-place install of the renamed Setup)"

$dgGuid = "48f36bc2-0bd7-5539-8d95-689049f322dc"
function InstallLocation() {
  return (Get-ItemProperty -LiteralPath "HKCU:\Software\$dgGuid" -Name InstallLocation).InstallLocation.TrimEnd("\")
}

function WaitProcess([string] $File, [string[]] $Arguments, [int] $Seconds, [hashtable] $Environment = @{}) {
  $info = New-Object System.Diagnostics.ProcessStartInfo $File
  foreach ($a in $Arguments) { [void]$info.ArgumentList.Add($a) }
  $info.UseShellExecute = $false
  foreach ($k in $Environment.Keys) { $info.Environment[$k] = $Environment[$k] }
  $p = [System.Diagnostics.Process]::Start($info)
  if (-not $p.WaitForExit($Seconds * 1000)) { $p.Kill($true); throw "$File timed out after $Seconds s" }
  return $p.ExitCode
}

function InstalledDir() {
  $dir = InstallLocation
  if (-not (Test-Path -LiteralPath (Join-Path $dir "$name.exe"))) { throw "DG registration has no matching installed executable" }
  return $dir
}

function NotesText([string] $Dir) {
  $notes = Join-Path $Dir "resources\app\desktop\windows\whatsnew\releases.json"
  $asar = Join-Path $Dir "resources\app.asar"
  if (Test-Path $notes) { return [IO.File]::ReadAllText($notes) }
  if (Test-Path $asar) { return [Text.Encoding]::UTF8.GetString([IO.File]::ReadAllBytes($asar)) }
  throw "Neither resources\app.asar nor resources\app was found in $Dir"
}

Write-Host "==> Silent install of the previous release: $PreviousInstaller"
$code = WaitProcess $PreviousInstaller @("/S", "/currentuser") 300
if ($code -ne 0) { throw "Previous installer exited with $code" }
$dir = InstalledDir
$before = (& (Join-Path $dir "resources\freehand\freehand.exe") --version | Out-String).Trim()
Write-Host "Installed previous version in ${dir}: $before"
$location = InstallLocation
Write-Host "InstallLocation before the upgrade: $location"
if ($before -match [regex]::Escape($Version)) { throw "The previous install already reports $Version" }
if ((NotesText $dir).Contains('"' + $Version + '"')) { throw "The previous install already contains the $Version What's new notes" }


# Seed user state BEFORE the upgrade in the prior version's actual default home.
# and desktop preferences (%APPDATA%\Freehand (Unofficial Windows)\state.json). Both must survive the upgrade intact.
$seedHome = Join-Path $env:USERPROFILE ($(if ($PreviousVersion -match "^0\.2\.") { ".freehand-dg" } else { ".freehand" }))
$userData = Join-Path $env:APPDATA "Freehand (Unofficial Windows)"
$seedDraftKey = "upgrade-seed-$PreviousVersion"
$seedDraftText = "Seeded draft before the $PreviousVersion upgrade: keep 0042 distinct from 42."
$seedScript = @'
import json, sqlite3, sys
from pathlib import Path
home = Path(sys.argv[1]); key, text, mode = sys.argv[2], sys.argv[3], sys.argv[4]
path = home / "workbench.sqlite3"
if mode == "seed":
    home.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.execute("CREATE TABLE IF NOT EXISTS ui (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
    row = db.execute("SELECT value FROM ui WHERE key = 'freehand.drafts'").fetchone()
    try:
        drafts = json.loads(row[0]) if row else {}
    except ValueError:
        drafts = {}
    if not isinstance(drafts, dict):
        drafts = {}
    drafts[key] = text
    db.execute("INSERT OR REPLACE INTO ui VALUES ('freehand.drafts', ?)", (json.dumps(drafts, ensure_ascii=False),))
    db.commit(); db.close()
    print("seeded")
else:
    if not path.exists():
        print("missing-db"); sys.exit(0)
    db = sqlite3.connect(path)
    row = db.execute("SELECT value FROM ui WHERE key = 'freehand.drafts'").fetchone()
    db.close()
    drafts = json.loads(row[0]) if row else {}
    print("preserved" if isinstance(drafts, dict) and drafts.get(key) == text else "lost")
'@
$seedPy = Join-Path ([IO.Path]::GetTempPath()) "fh-upgrade-seed-$PreviousVersion.py"
[IO.File]::WriteAllText($seedPy, $seedScript)
function DraftState([string] $Mode) {
  $out = & uv run --no-project --python 3.12.10 python $seedPy $seedHome $seedDraftKey $seedDraftText $Mode
  if ($LASTEXITCODE) { throw "Draft seed/check failed ($LASTEXITCODE)" }
  return ($out | Out-String).Trim()
}
Write-Host "==> Seed a draft and a preference before the upgrade"
if ((DraftState "seed") -ne "seeded") { throw "Could not seed the draft" }
New-Item -ItemType Directory -Force -Path $userData | Out-Null
$stateFile = Join-Path $userData "state.json"
$state = @{}
if (Test-Path $stateFile) {
  try { (Get-Content $stateFile -Raw | ConvertFrom-Json).PSObject.Properties | ForEach-Object { $state[$_.Name] = $_.Value } } catch { $state = @{} }
}
$state["language"] = "he"
$state["theme"] = "omarchy"
[IO.File]::WriteAllText($stateFile, ($state | ConvertTo-Json -Compress))
Write-Host "Seeded draft '$seedDraftKey' and preferences language=he, theme=omarchy"

Write-Host "==> Silent upgrade with the renamed Setup: $Installer"
if ((Split-Path $Installer -Leaf) -cne "Freehand-DG-Windows-$Version-x64-Setup.exe") { throw "Unexpected Setup file name: $Installer" }
if ($PreviousVersion -eq "0.1.6-win.2") {
  # Its historical default is now reserved for Microsoft FreeHand.
  # Verify fail-closed behavior, then recover only the clean CI fixture.
  . (Join-Path $PSScriptRoot "Test-LegacyReservedLocation.ps1")
  Test-LegacyReservedLocation -Installer $Installer -LegacyDir $dir -StateFiles @((Join-Path $seedHome "workbench.sqlite3"), $stateFile)
  $location = Join-Path $env:LOCALAPPDATA "Programs\freehand-dg"
} else {
  $code = WaitProcess $Installer @("/S", "/currentuser") 300
  if ($code -ne 0) { throw "Upgrade installer exited with $code" }
}
$dir2 = InstalledDir
if ($dir2 -ne $location) { throw "The install went to $dir2 instead of the expected folder $location" }
$cli = Join-Path $dir2 "resources\freehand\freehand.exe"
$location2 = InstallLocation
if ($location2 -ne $location) { throw "InstallLocation is $location2 instead of $location" }
Write-Host "InstallLocation after the upgrade: $location2"
$after = (& $cli --version | Out-String).Trim()
Write-Host "After upgrade: $after (the command-line tool reports the upstream version)"
# The port version is in the What's new notes packaged with the desktop app.
if (-not (NotesText $dir2).Contains('"' + $Version + '"')) { throw "The upgraded app does not contain the $Version What's new notes" }
Write-Host "Upgraded app contains the $Version What's new notes"
$copies = @(Get-ChildItem (Join-Path $env:LOCALAPPDATA "Programs") -Recurse -Filter "$name.exe" -ErrorAction SilentlyContinue)
if ($copies.Count -ne 1) { throw "Expected one installed copy after the upgrade, found $($copies.Count)" }

$fhHome = Join-Path ($(if ($env:RUNNER_TEMP) { $env:RUNNER_TEMP } else { $env:TEMP })) "fh-upgrade-home-$PreviousVersion"
New-Item -ItemType Directory -Force -Path $fhHome | Out-Null
$env:FREEHAND_HOME = $fhHome
Write-Host "==> Desktop app smoke check after the upgrade (FREEHAND_DESKTOP_SMOKE=1)"
$code = WaitProcess (Join-Path $dir2 "$name.exe") @() 180 @{ FREEHAND_DESKTOP_SMOKE = "1"; FREEHAND_HOME = $fhHome }
Write-Host "upgraded app smoke exit code: $code"
if ($code -ne 0) { throw "The upgraded desktop app's smoke check failed ($code)" }
Get-Process -Name freehand -ErrorAction SilentlyContinue | Where-Object { $_.Path -eq $cli } | Stop-Process -Force -ErrorAction SilentlyContinue

Write-Host "==> Packaged Delivery Guard evidence and Evidence drawer (upgrade)"
$proj = Join-Path $fhHome "evidence-project"
New-Item -ItemType Directory -Force -Path (Join-Path $proj "tests"), (Join-Path $proj "src") | Out-Null
[IO.File]::WriteAllText((Join-Path $proj "src/ids.py"), "def fmt(n):" + [char]10 + "    return str(n).zfill(4)" + [char]10)
[IO.File]::WriteAllText((Join-Path $proj "tests/test_ids.py"), "from ids import fmt" + [char]10 + [char]10 + "def test_ids():" + [char]10 + "    assert fmt(42) == '0042'" + [char]10)
git -C $proj init -q
git -C $proj add .
git -C $proj -c user.name=smoke -c user.email=smoke@example.com commit -q -m "sealed"
Push-Location $proj
try {
  $line = & $cli web --background | Select-Object -First 1
  if ($LASTEXITCODE) { throw "freehand.exe web --background failed after the upgrade" }
  $server = $line | ConvertFrom-Json
  $url = [Uri]$server.url
  $token = ($server.url -split "token=")[1]
  $base = "$($url.Scheme)://$($url.Authority)"
  & uv run --no-project --python 3.12.10 python (Join-Path $PSScriptRoot "check-packaged-evidence.py") $base $token $proj "upgrade-$PreviousVersion"
  $rc = $LASTEXITCODE
  try { Invoke-RestMethod -Method Post -Uri "$base/api/shutdown" -Headers @{ Authorization = "Bearer $token" } -ContentType "application/json" -Body "{}" -TimeoutSec 20 | Out-Null } catch {}
  if ($rc) { throw "Packaged evidence checks failed after the upgrade" }
} finally { Pop-Location }


Write-Host "==> Seeded draft and preference after the upgrade"
$draftAfter = DraftState "check"
if ($draftAfter -ne "preserved") { throw "The seeded draft was not preserved by the upgrade ($draftAfter)" }
if (-not (Test-Path $stateFile)) { throw "The desktop preferences file is missing after the upgrade" }
$stateAfter = Get-Content $stateFile -Raw | ConvertFrom-Json
if ($stateAfter.language -ne "he" -or $stateAfter.theme -ne "omarchy") { throw "The seeded preferences were not preserved by the upgrade" }
Write-Host "Seeded draft and preferences (language=he, theme=omarchy) preserved by the $PreviousVersion -> $Version upgrade"

Write-Host "==> Silent uninstall"
$deadline = (Get-Date).AddSeconds(20)
while ((Get-Process -Name freehand -ErrorAction SilentlyContinue | Where-Object { $_.Path -eq $cli }) -and (Get-Date) -lt $deadline) { Start-Sleep -Milliseconds 250 }
$uninstaller = Get-ChildItem $dir2 -Filter "Uninstall*.exe" | Select-Object -First 1
$code = WaitProcess $uninstaller.FullName @("/S", "/currentuser") 300
if ($code -ne 0) { throw "Uninstall failed ($code)" }
$installKey = "HKCU:\Software\$dgGuid"
$arpKey = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\$dgGuid"
$deadline = (Get-Date).AddSeconds(90)
while (((Test-Path -LiteralPath $dir2) -or (Test-Path -LiteralPath $installKey) -or (Test-Path -LiteralPath $arpKey)) -and (Get-Date) -lt $deadline) {
  Start-Sleep -Seconds 1
}
if (Test-Path -LiteralPath $dir2) { throw "Uninstall left the installation directory behind ($code)" }
foreach ($key in @("HKCU:\Software\$dgGuid", "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\$dgGuid")) {
  if (Test-Path -LiteralPath $key) { throw "Uninstall left DG registration: $key" }
}
Write-Host "Upgrade test passed: $PreviousVersion -> $Version."
