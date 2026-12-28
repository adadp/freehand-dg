# SPDX-FileCopyrightText: 2026 ADADP AI LTD
# SPDX-License-Identifier: MIT
# CI/disposable machines only: verify the historical DG installer in the
# now-reserved Microsoft default is refused, then use a separate fresh install.
function Test-LegacyReservedLocation {
  param(
    [Parameter(Mandatory=$true)] [string] $Installer,
    [Parameter(Mandatory=$true)] [string] $LegacyDir,
    [Parameter(Mandatory=$true)] [string[]] $StateFiles
  )
  $legacy = Join-Path $env:LOCALAPPDATA "Programs\freehand-desktop"
  $dedicated = Join-Path $env:LOCALAPPDATA "Programs\freehand-dg"
  $id = "48f36bc2-0bd7-5539-8d95-689049f322dc"
  $installKey = "HKCU:\Software\$id"
  $arpKey = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\$id"
  if ($LegacyDir -ne $legacy -or (Test-Path -LiteralPath $dedicated)) {
    throw "Expected the isolated historical DG install at the reserved path, with no dedicated install"
  }
  if ((Get-ItemProperty -LiteralPath $installKey).InstallLocation.TrimEnd("\") -ne $legacy -or
      (Get-ItemProperty -LiteralPath $arpKey).DisplayVersion -ne "0.1.6-win.2" -or
      (Test-Path -LiteralPath (Join-Path $legacy "Freehand.exe")) -or
      (Test-Path -LiteralPath (Join-Path $legacy "Uninstall Freehand.exe"))) {
    throw "The historical DG-only test fixture is not established; do not uninstall"
  }
  function TreeHashes([string] $Root) {
    @(Get-ChildItem -LiteralPath $Root -File -Recurse -Force | Sort-Object FullName | ForEach-Object {
      "$($_.FullName.Substring($Root.Length))|$($_.Length)|$((Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash)"
    })
  }
  function RegistryValues([string] $Key) {
    $k = Get-Item -LiteralPath $Key
    @($k.GetValueNames() | Sort-Object | ForEach-Object {
      "$_|$($k.GetValueKind($_))|$(ConvertTo-Json -InputObject ($k.GetValue($_)) -Compress)"
    })
  }
  function StateHashes {
    @($StateFiles | ForEach-Object {
      if (-not (Test-Path -LiteralPath $_ -PathType Leaf)) { throw "Missing seeded state: $_" }
      "$_|$((Get-FileHash -LiteralPath $_ -Algorithm SHA256).Hash)"
    })
  }
  function AssertEqual($Before, $After, [string] $Label) {
    if (@(Compare-Object -ReferenceObject @($Before) -DifferenceObject @($After) -CaseSensitive).Count) {
      throw "$Label changed unexpectedly"
    }
  }
  $priorFiles = TreeHashes $legacy
  $priorInstall = RegistryValues $installKey
  $priorArp = RegistryValues $arpKey
  $priorState = StateHashes
  if ($priorFiles.Count -lt 3) { throw "Legacy payload inventory incomplete" }
  $blocked = WaitProcess $Installer @("/S", "/currentuser") 300
  if ($blocked -ne 2) { throw "Reserved-location install did not refuse with code 2 ($blocked)" }
  AssertEqual $priorFiles (TreeHashes $legacy) "Legacy payload"
  AssertEqual $priorInstall (RegistryValues $installKey) "Legacy install registration"
  AssertEqual $priorArp (RegistryValues $arpKey) "Legacy uninstall registration"
  AssertEqual $priorState (StateHashes) "Seeded state after refusal"
  if (Test-Path -LiteralPath $dedicated) { throw "Refusal created a new installation" }
  Write-Host "Reserved-location refusal verified: $($priorFiles.Count) unchanged files, both registry keys, and seeded state."
  # Only the historic DG-only fixture is removed, using its own uninstaller.
  $oldUninstaller = @(Get-ChildItem -LiteralPath $legacy -File -Filter "Uninstall*.exe")
  if ($oldUninstaller.Count -ne 1 -or $oldUninstaller[0].Name -ne "Uninstall Freehand (Unofficial Windows).exe") {
    throw "Unexpected legacy uninstaller identity"
  }
  $code = WaitProcess $oldUninstaller[0].FullName @("/S", "/currentuser") 300
  if ($code -ne 0) { throw "Legacy uninstaller exited with $code" }
  $deadline = (Get-Date).AddSeconds(90)
  while (((Test-Path -LiteralPath $legacy) -or (Test-Path -LiteralPath $installKey) -or (Test-Path -LiteralPath $arpKey)) -and (Get-Date) -lt $deadline) {
    Start-Sleep -Seconds 1
  }
  if ((Test-Path -LiteralPath $legacy) -or (Test-Path -LiteralPath $installKey) -or (Test-Path -LiteralPath $arpKey)) {
    throw "Legacy uninstall did not clear its payload and registrations"
  }
  AssertEqual $priorState (StateHashes) "Seeded state after legacy uninstall"
  $code = WaitProcess $Installer @("/S", "/currentuser") 300
  if ($code -ne 0) { throw "Fresh dedicated installer exited with $code" }
  if ((Get-ItemProperty -LiteralPath $installKey).InstallLocation.TrimEnd("\") -ne $dedicated -or
      (Get-ItemProperty -LiteralPath $arpKey).InstallLocation.TrimEnd("\") -ne $dedicated -or
      (Test-Path -LiteralPath $legacy) -or
      -not (Test-Path -LiteralPath (Join-Path $dedicated "Freehand (Unofficial Windows).exe"))) {
    throw "Fresh install did not land exclusively in the dedicated DG directory"
  }
  AssertEqual $priorState (StateHashes) "Seeded state after fresh installation"
  Write-Host "Separate fresh DG installation verified; legacy data and preferences remain unchanged."
}
