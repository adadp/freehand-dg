# SPDX-FileCopyrightText: 2026 ADADP AI LTD
# SPDX-License-Identifier: MIT
<#
.SYNOPSIS
  Builds the unofficial native Windows x64 installer of FreeHand (desktop app + frozen CLI), locally or in CI.

.DESCRIPTION
  Clones microsoft/FreeHand at -Ref, prepares it with scripts/prepare-source.js (copies overlay/, the files the port adds,
  then applies patches/freehand-windows-integration.patch, its edits to upstream's files), runs the required tests,
  freezes the CLI with PyInstaller and builds the NSIS installer with electron-builder (--publish never).
  Writes to -OutDir: the installer, its .blockmap, latest.yml (the updater's metadata), SHA256SUMS.txt and logs/.
  Nothing is published or pushed. Unofficial community build; not affiliated with Microsoft.

  Needs Git for Windows, Node.js 22.12+ and uv (-InstallMissing installs them with winget).

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File scripts\Build-FreehandWindows.ps1 -Ref v0.2.2 -InstallMissing
#>
[CmdletBinding()]
param(
  [string] $Ref = "v0.2.2",
  # The app version: <upstream>-win.<n> for releases. Local builds default to <upstream>-win.0, which every release
  # of the same upstream version updates.
  [string] $Version = "",
  [string] $Patch = (Join-Path $PSScriptRoot "..\patches\freehand-windows-integration.patch"),
  # The files the port adds, copied in before -Patch is applied. -Overlay "" applies -Patch on its own (for example an
  # older self-contained patch).
  [string] $Overlay = (Join-Path $PSScriptRoot "..\overlay"),
  [string] $WorkDir = (Join-Path $env:USERPROFILE "freehand-win-build"),
  [string] $OutDir = "",
  [switch] $InstallMissing,
  [switch] $SkipTests,
  # Also run upstream's whole Python suite, for information only (much of it was written for POSIX)
  [switch] $FullSuite,
  # What the Linux preflight found (CI passes them, with -RequireIdentity). The build stops right after the clone if the
  # upstream commit differs, and right after the source is prepared if the prepared tree differs, before any dependency is
  # installed. A standalone local build may leave them out; a value that is given must be a valid, matching ID.
  [string] $ExpectedUpstreamCommit = "",
  [string] $ExpectedPreparedTree = "",
  [switch] $RequireIdentity
)
$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest
$PSNativeCommandUseErrorActionPreference = $false
# Exact versions, the ones the 0.1.5-win.4 release build resolved to, so a new release of one of them cannot change a
# build unannounced
$PythonVersion = "3.12.10"
$PyInstallerPins = @("--with", "pyinstaller==6.22.3", "--with", "pyinstaller-hooks-contrib==2026.11")

function Step($text) { Write-Host "`n==> $text" -ForegroundColor Cyan }
function Run([string] $What, [scriptblock] $Block, [string] $Log = "") {
  $ErrorActionPreference = "Continue"            # a native tool writing to stderr is not a failure; its exit code is
  if ($Log) { & $Block 2>&1 | Tee-Object -FilePath $Log -Append | Out-Host } else { & $Block }
  if ($LASTEXITCODE) { throw "$What failed (exit $LASTEXITCODE)" }
}
function Need($name, $winget, $text) {
  if (-not (Get-Command $name -ErrorAction SilentlyContinue)) {
    if ($InstallMissing) {
      Write-Host "Installing $name with winget ($winget)..."
      winget install --id $winget -e --accept-source-agreements --accept-package-agreements
      $env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User")
    }
    if (-not (Get-Command $name -ErrorAction SilentlyContinue)) { throw "$name is required. $text" }
  }
}

$Patch = (Resolve-Path $Patch).Path
if ($Overlay) { $Overlay = (Resolve-Path $Overlay).Path }
$repoRoot = Split-Path -Parent $PSScriptRoot
if (-not $OutDir) { $OutDir = Join-Path $WorkDir "release-artifacts" }
New-Item -ItemType Directory -Force -Path $WorkDir, $OutDir | Out-Null
$OutDir = (Resolve-Path $OutDir).Path
$Logs = Join-Path $OutDir "logs"
New-Item -ItemType Directory -Force -Path $Logs | Out-Null
$upstream = $Ref -replace '^v', ''
if (-not $Version) {
  $Version = if ($upstream -match '-') { "$upstream.win.0" } else { "$upstream-win.0" }
}
if ($Version -notmatch '^\d+\.\d+\.\d+-([0-9A-Za-z.-]+\.)?win\.\d+$') { throw "Version must look like 0.1.3-win.1, not $Version" }
if ($RequireIdentity) {
  foreach ($pair in @(@("ExpectedUpstreamCommit", $ExpectedUpstreamCommit), @("ExpectedPreparedTree", $ExpectedPreparedTree))) {
    if ($pair[1] -cnotmatch '^[0-9a-f]{40}\z') { throw "-$($pair[0]) is missing or not a 40-digit lowercase hex ID, and -RequireIdentity is set" }
  }
}

Step "Checking prerequisites"
Need git  "Git.Git"           "Install Git for Windows: https://gitforwindows.org/"
Need node "OpenJS.NodeJS.LTS" "Install Node.js 22.12 or later: https://nodejs.org/"
Need uv   "astral-sh.uv"      "Install uv: https://docs.astral.sh/uv/"
$nodeVersion = [version]((node --version).TrimStart("v"))
if ($nodeVersion -lt [version]"22.12.0") { throw "Node.js $nodeVersion is too old; 22.12 or later is needed." }
$gitRoot = Split-Path (Split-Path (Get-Command git).Source -Parent) -Parent
$bash = @((Join-Path $gitRoot "bin\bash.exe"), (Join-Path $env:ProgramFiles "Git\bin\bash.exe")) |
  Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $bash) { throw "Git for Windows' bash.exe was not found. FreeHand needs it to run commands." }
Write-Host "FreeHand $Ref -> $Version | git $((git --version)) | node $nodeVersion | $((uv --version)) | bash $bash"

Step "Getting microsoft/FreeHand $Ref"
$src = Join-Path $WorkDir "FreeHand-$Ref"
if (Test-Path $src) { Remove-Item -Recurse -Force $src }
Run "git clone" { git -c core.autocrlf=false -c advice.detachedHead=false clone --quiet --depth 1 --branch $Ref https://github.com/microsoft/FreeHand.git $src }
# the same check on Linux (preflight) and here: the identity scripts/source-identity.js prints, and enforces when given one
$identity = Join-Path $repoRoot "scripts\source-identity.js"
$patchLog = Join-Path $Logs "patch-apply.log"
Run "Upstream commit check" {
  $idArgs = @("commit", "--src", $src)
  if ($ExpectedUpstreamCommit) { $idArgs += @("--expect", $ExpectedUpstreamCommit) }
  node $identity @idArgs
} $patchLog
Push-Location $src
try {
  Step "Preparing the source: the overlay, then the integration patch"
  $prepArgs = @("--src", $src, "--patch", $Patch)
  $prepArgs += if ($Overlay) { @("--overlay", $Overlay) } else { @("--no-overlay") }
  Run "Preparing the source" { node (Join-Path $repoRoot "scripts\prepare-source.js") @prepArgs } $patchLog
  # Electron Builder ships the prepared checkout's LICENSE, not the port repository's LICENSE.
  # Fail before packaging if the Microsoft and ADADP notices have diverged.
  $portLicense = [IO.File]::ReadAllText((Join-Path $repoRoot "LICENSE")).Replace("`r`n", "`n")
  $preparedLicense = [IO.File]::ReadAllText((Join-Path $src "LICENSE")).Replace("`r`n", "`n")
  if ($preparedLicense -cne $portLicense) { throw "Prepared LICENSE differs from the port's combined MIT license" }
  Run "Prepared tree check" {
    $idArgs = @("tree", "--src", $src)
    if ($ExpectedPreparedTree) { $idArgs += @("--expect", $ExpectedPreparedTree) }
    node $identity @idArgs
  } $patchLog

  # The in-app manual (Help -> Freehand DG Manual): the viewer's libraries and all twenty manuals live in this repository, not
  # in the patch, so the patch stays small. They are checked against vendor\manual\SHA256SUMS and copied into the app.
  Step "Adding the manual viewer's libraries and the manual"
  $manualDir = Join-Path $src "desktop\windows\manual"
  $vendorDir = Join-Path $manualDir "vendor"
  New-Item -ItemType Directory -Force -Path $vendorDir | Out-Null
  foreach ($line in Get-Content (Join-Path $repoRoot "vendor\manual\SHA256SUMS")) {
    if ($line -notmatch '^([0-9a-f]{64})\s+\*?(\S+)$') { continue }
    $file = Join-Path $repoRoot "vendor\manual\$($Matches[2])"
    if ((Get-FileHash $file -Algorithm SHA256).Hash.ToLower() -ne $Matches[1]) { throw "vendor\manual\$($Matches[2]) does not match SHA256SUMS" }
    Copy-Item $file $vendorDir -Force
  }
  Copy-Item (Join-Path $repoRoot "vendor\manual\LICENSES.txt") $vendorDir -Force
  Run "Stage twenty manuals" { node (Join-Path $repoRoot "scripts\stage-manuals.js") (Join-Path $repoRoot "docs") $manualDir } (Join-Path $Logs "manuals.log")

  # What's new (desktop\windows\whatsnew.js): the notes of every release, in all twenty languages, live in this repository
  # (whatsnew\releases.json) and are checked against CHANGELOG.md, then copied into the app like the manual
  Step "Adding the What's new notes"
  Run "check-whatsnew" { node (Join-Path $repoRoot "scripts\check-whatsnew.js") $Version --all-locales } (Join-Path $Logs "whatsnew.log")
  $newsDir = Join-Path $src "desktop\windows\whatsnew"
  New-Item -ItemType Directory -Force -Path $newsDir | Out-Null
  Copy-Item (Join-Path $repoRoot "whatsnew\releases.json") (Join-Path $newsDir "releases.json") -Force

  $env:PYTHONUTF8 = "1"
  Step "Installing Python dependencies (uv, Python $PythonVersion)"
  Run "uv sync" { uv sync --python $PythonVersion --extra dev } (Join-Path $Logs "uv-sync.log")

  Step "Installing Node dependencies"
  Push-Location desktop
  try { Run "npm ci" { npm ci --no-audit --no-fund } (Join-Path $Logs "npm-ci.log") } finally { Pop-Location }

  Step "Tool versions"
  Run "Tool versions" {
    git --version
    Write-Output "node $(node --version)"
    Write-Output "npm $(npm --version)"
    uv --version
    uv run --no-sync python --version
    Write-Output "PyInstaller $(uv run --no-sync @PyInstallerPins python -m PyInstaller --version)"
    Push-Location desktop
    try { Write-Output "electron-builder $(npx --no-install electron-builder --version)" } finally { Pop-Location }
  } (Join-Path $Logs "tool-versions.log")

  if (-not $SkipTests) {
    Step "Required tests: the Windows port and the updater"
    # the skill archive test reads the port repository's own fixture (it is not part of the upstream tree)
    $env:FREEHAND_TEST_SKILL_ZIP = Join-Path $repoRoot "tests\fixtures\android-kotlin-skill.zip"
    if (-not (Test-Path -LiteralPath $env:FREEHAND_TEST_SKILL_ZIP)) { throw "Missing test fixture: $env:FREEHAND_TEST_SKILL_ZIP" }
    Run "Windows port tests" { uv run --no-sync pytest -q -rs -p no:cacheprovider tests/test_windows_port.py tests/test_windows_no_console.py tests/test_tui.py::test_open_url_windows_uses_native_shell_without_console tests/test_windows_extras.py tests/test_windows_acp.py tests/test_workbench_open_folder_windows.py tests/test_session_discovery_windows_port.py tests/test_winpty.py tests/test_win_dg_home.py tests/test_connections.py tests/test_updates.py::test_frozen_windows_never_checks_or_prompts_for_upstream_pypi } (Join-Path $Logs "tests-required.log")
    Run "Ignored-file safety and Windows snapshot admission" { uv run --no-sync pytest -q -rs -p no:cacheprovider tests/test_snapshot_ignored_safety.py tests/test_snapshot_app_state.py tests/test_snapshots.py tests/test_web_locales.py } (Join-Path $Logs "tests-snapshot-safety.log")
    # A successful pytest exit is not sufficient when a required case is absent or skipped.
    $rewindReport = Join-Path $Logs ("tests-rewind-safety-" + [guid]::NewGuid().ToString("N") + ".xml")
    if (Test-Path -LiteralPath $rewindReport) { throw "Unexpected existing rewind report: $rewindReport" }
    $rewindStarted = [DateTime]::UtcNow
    Run "Required file and conversation rewind refusal" {
      uv run --no-sync pytest -v -rs -p no:cacheprovider --runxfail -o junit_family=xunit2 "--junitxml=$rewindReport" 'tests/test_rewind_preview.py::test_file_comparison_refusal_keeps_conversation_and_checkpoint[code]' 'tests/test_rewind_preview.py::test_file_comparison_refusal_keeps_conversation_and_checkpoint[both]'
    } (Join-Path $Logs "tests-rewind-safety.log")
    if (-not (Test-Path -LiteralPath $rewindReport -PathType Leaf)) { throw "Missing required rewind report: $rewindReport" }
    if ((Get-Item -LiteralPath $rewindReport).LastWriteTimeUtc -lt $rewindStarted) { throw "Stale required rewind report: $rewindReport" }
    $xmlSettings = [System.Xml.XmlReaderSettings]::new()
    $xmlSettings.DtdProcessing = [System.Xml.DtdProcessing]::Prohibit
    $xmlSettings.XmlResolver = $null
    $rewindXml = [System.Xml.XmlDocument]::new()
    $rewindXml.XmlResolver = $null
    $rewindReader = [System.Xml.XmlReader]::Create($rewindReport, $xmlSettings)
    try { $rewindXml.Load($rewindReader) } finally { $rewindReader.Dispose() }
    $rewindSuites = @($rewindXml.SelectNodes("/testsuites/testsuite"))
    if ($rewindSuites.Count -ne 1) { throw "Expected exactly one required rewind suite" }
    $rewindSuite = $rewindSuites[0]
    if ($rewindSuite.GetAttribute("tests") -cne "2" -or
        $rewindSuite.GetAttribute("failures") -cne "0" -or
        $rewindSuite.GetAttribute("errors") -cne "0" -or
        $rewindSuite.GetAttribute("skipped") -cne "0") { throw "Required rewind suite did not report two ordinary passes" }
    $rewindCases = @($rewindSuite.SelectNodes("testcase"))
    if ($rewindCases.Count -ne 2 -or $rewindXml.SelectNodes("//testcase").Count -ne 2) { throw "Expected exactly two required rewind cases" }
    foreach ($variant in @("code", "both")) {
      $expectedName = "test_file_comparison_refusal_keeps_conversation_and_checkpoint[$variant]"
      $matchingCases = @($rewindCases | Where-Object {
        $_.GetAttribute("classname") -ceq "tests.test_rewind_preview" -and $_.GetAttribute("name") -ceq $expectedName
      })
      if ($matchingCases.Count -ne 1 -or $matchingCases[0].SelectNodes("failure|error|skipped").Count -ne 0) {
        throw "Required rewind case absent, duplicated or nonpassing: $expectedName"
      }
    }
    Write-Host "Required rewind gate: both [code] and [both] passed ($rewindReport)"
    Run "Required final safety and Git target cases" {
      uv run --no-sync python (Join-Path $repoRoot "scripts\required-final-safety.py") --manifest (Join-Path $repoRoot "scripts\final-safety-cases.json") --logs $Logs
    } (Join-Path $Logs "tests-final-safety.log")
    Run "Delivery Guard offline tests" { uv run --no-sync pytest -q -rs -p no:cacheprovider tests/test_delivery_guard.py tests/test_delivery_guard_evidence.py tests/test_dg_chatgpt_signin.py tests/test_win_dg_review_port.py tests/test_delivery_guard_phase_a.py tests/test_delivery_guard_phase_b.py tests/test_delivery_guard_phase_c.py } (Join-Path $Logs "tests-delivery-guard.log")
    Run "Delivery Guard composer and connection alias browser regressions" { uv run --no-sync pytest -q -rs -p no:cacheprovider --suite=browser --require-browser tests/test_dg_composer_windows.py tests/test_web_model_picker_groups.py::test_dg_default_alias_does_not_hide_a_connection_from_another_session tests/test_delivery_guard_plan.py::test_direct_work_stops_when_candidate_scope_is_unavailable tests/test_ws3_appearance.py::test_welcome_artwork_english_hebrew_all_themes tests/test_locale_foundation_windows.py tests/test_locale_pilot_windows.py tests/test_delivery_guard_phase_b.py::test_browser_acknowledgment_and_local_attribution tests/test_delivery_guard_phase_b.py::test_browser_all_18_locales_finding_controls_and_rtl_hashes tests/test_delivery_guard_phase_c.py::test_browser_native_check_and_all_locales tests/test_delivery_guard_win3.py } (Join-Path $Logs "tests-port-browser.log")
    Run "ACP tests (upstream's, on Windows)" { uv run --no-sync pytest -q -rs -p no:cacheprovider tests/test_acp.py tests/test_acp_mcp.py } (Join-Path $Logs "tests-acp.log")
    Run "Updater tests" { node --test tests/desktop_updates_windows.js tests/desktop_updates.js tests/desktop_release_updates.js tests/desktop_about_windows.js tests/desktop_dg_modal_menu_windows.js tests/desktop_tray_windows.js tests/desktop_manual_windows.js tests/desktop_language_windows.js tests/web_hebrew.js tests/web_hebrew_complete.js tests/web_locale_registry.js tests/web_locale_pilot.js tests/web_undo_persistence_locale.js tests/web_v022_catalogs.js tests/desktop_v022_quit_windows.js tests/desktop_locale_catalogs_windows.js tests/desktop_locale_documents_windows.js tests/desktop_themes_windows.js tests/desktop_update_window_windows.js tests/desktop_startup_windows.js tests/desktop_whatsnew_windows.js tests/desktop_contextmenu_windows.js tests/desktop_shortcuts_windows.js tests/desktop_installer_branding_windows.js tests/desktop_attribution_windows.js tests/desktop_git_prerequisite_windows.js tests/desktop_profile_windows.js } (Join-Path $Logs "tests-required.log")
    if ($FullSuite) {
      Step "Upstream's whole suite (information only)"
      $ErrorActionPreference = "Continue"
      uv run --no-sync pytest -q -p no:cacheprovider -m "not browser" tests 2>&1 |
        Tee-Object -FilePath (Join-Path $Logs "tests-full-suite.log") | Select-Object -Last 40 | Out-Host
      $global:LASTEXITCODE = 0
      $ErrorActionPreference = "Stop"
    }
  }

  Step "Freezing the CLI (PyInstaller)"
  Run "PyInstaller bundle" { uv run --python $PythonVersion @PyInstallerPins python desktop/scripts/bundle-cli.py } (Join-Path $Logs "bundle-cli.log")

  Step "Building the installer (electron-builder, NSIS x64, $Version)"
  Push-Location desktop
  try {
    $env:CSC_IDENTITY_AUTO_DISCOVERY = "false"
    $env:FREEHAND_WIN_VERSION = $Version
    $env:FREEHAND_UPSTREAM_TAG = $Ref                 # Help -> About Freehand names the upstream build
    $env:FREEHAND_UPSTREAM_COMMIT = (git rev-parse HEAD)
    Run "electron-builder" { npx electron-builder --config electron-builder.win.js --win nsis --x64 --publish never } (Join-Path $Logs "electron-builder.log")
  } finally { Pop-Location; Remove-Item Env:FREEHAND_WIN_VERSION, Env:FREEHAND_UPSTREAM_TAG, Env:FREEHAND_UPSTREAM_COMMIT -ErrorAction SilentlyContinue }

  $built = Join-Path $src "desktop\release-win"
  $exe = "Freehand-DG-Windows-$Version-x64-Setup.exe"
  foreach ($name in @($exe, "$exe.blockmap", "latest.yml")) {
    if (-not (Test-Path (Join-Path $built $name))) { throw "electron-builder did not produce $name" }
    Copy-Item (Join-Path $built $name) $OutDir -Force
  }
  $sums = foreach ($name in @($exe, "$exe.blockmap", "latest.yml")) {
    "{0}  {1}" -f (Get-FileHash (Join-Path $OutDir $name) -Algorithm SHA256).Hash.ToLower(), $name
  }
  $sums | Set-Content -Encoding ascii (Join-Path $OutDir "SHA256SUMS.txt")
  Set-Content -Encoding ascii (Join-Path $OutDir "BUILD-INFO.txt") "upstream=$Ref`nversion=$Version`nupstream_commit=$((git rev-parse HEAD))"
  Step "Done"
  $sums | ForEach-Object { Write-Host $_ }
  Write-Host "Output: $OutDir"
  Write-Host "The installer is unsigned: SmartScreen will warn (More info -> Run anyway)."
} finally { Pop-Location }
