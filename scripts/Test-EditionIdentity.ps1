# SPDX-FileCopyrightText: 2026 ADADP AI LTD
# SPDX-License-Identifier: MIT
<#
.SYNOPSIS
  Read-only identity check for an already running pair of installations in an authorized disposable Windows guest.
  Does not launch, install, stop, migrate, or uninstall anything. Does not print bearer tokens or profile contents.
  Use ordinary shortcuts before invoking this check. Do not run on a real/personal profile.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)] [string] $OfficialHome,
    [Parameter(Mandatory)] [string] $OfficialBackend,
    [Parameter(Mandatory)] [string] $DGHome,
    [Parameter(Mandatory)] [string] $DGBackend,
    [Parameter(Mandatory)] [switch] $DisposableGuest,
    [switch] $ExplicitOverride
)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
if (-not $DisposableGuest) { throw 'Use an independently authorized disposable Windows guest with synthetic data only.' }
if (-not $ExplicitOverride) {
    if ($env:FREEHAND_HOME -or $env:FREEHAND_BIN -or $env:FREEHAND_DESKTOP_SMOKE) {
        throw 'Default identity check requires no home, binary, or smoke overrides.'
    }
    if ([IO.Path]::GetFullPath($OfficialHome) -ne (Join-Path $env:USERPROFILE '.freehand') -or
        [IO.Path]::GetFullPath($DGHome) -ne (Join-Path $env:USERPROFILE '.freehand-dg')) {
        throw 'The default check requires the independent edition-specific paths.'
    }
}
Add-Type -AssemblyName System.Net.Http
function ReadIdentity([string] $Home, [string] $ExpectedBackend) {
    $resolvedHome = (Resolve-Path -LiteralPath $Home).Path
    $expected = (Resolve-Path -LiteralPath $ExpectedBackend).Path
    $state = Get-Content -LiteralPath (Join-Path $resolvedHome 'web.json') -Raw | ConvertFrom-Json
    $uri = [Uri]$state.url
    if ($uri.Scheme -ne 'http' -or $uri.Host -ne '127.0.0.1' -or $uri.Port -le 0 -or
        -not $state.token -or [int]$state.pid -le 0) { throw 'Invalid local service state.' }
    $handler = [System.Net.Http.HttpClientHandler]::new()
    $handler.UseProxy = $false
    $handler.AllowAutoRedirect = $false
    $client = [System.Net.Http.HttpClient]::new($handler)
    try {
        $client.Timeout = [TimeSpan]::FromSeconds(5)
        $client.DefaultRequestHeaders.Authorization =
            [System.Net.Http.Headers.AuthenticationHeaderValue]::new('Bearer', [string]$state.token)
        $reply = $client.GetStringAsync("http://127.0.0.1:$($uri.Port)/api/ping").GetAwaiter().GetResult() | ConvertFrom-Json
        if ([int]$reply.pid -ne [int]$state.pid -or $reply.build -cne $state.build) {
            throw 'State file and responding backend identity differ.'
        }
        $process = Get-Process -Id ([int]$state.pid) -ErrorAction Stop
        $actual = (Resolve-Path -LiteralPath $process.Path).Path
        if ($actual -ne $expected) { throw 'The actual running backend is not the expected executable.' }
        [ordered]@{
            Home = $resolvedHome
            Backend = $actual
            BackendSHA256 = (Get-FileHash -LiteralPath $actual -Algorithm SHA256).Hash.ToLowerInvariant()
            PID = [int]$process.Id
            StartTimeUtc = $process.StartTime.ToUniversalTime().ToString('o')
            Port = $uri.Port
            Build = [string]$reply.build
            Version = [string]$reply.version
            Busy = [bool]$reply.busy
        }
    } finally {
        $client.Dispose()
        $handler.Dispose()
    }
}
$a = ReadIdentity $OfficialHome $OfficialBackend
$b = ReadIdentity $DGHome $DGBackend
if ($a.Home -eq $b.Home -or $a.Backend -eq $b.Backend -or $a.PID -eq $b.PID -or
    $a.Port -eq $b.Port -or $a.Build -eq $b.Build) {
    throw 'The two editions do not have independent backend identities.'
}
[ordered]@{ Mode = $(if ($ExplicitOverride) { 'explicit-overrides' } else { 'default' });
            Official = $a; DG = $b; Distinct = $true } | ConvertTo-Json -Depth 4
