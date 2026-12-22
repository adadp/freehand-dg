# SPDX-FileCopyrightText: 2026 ADADP AI LTD
# SPDX-License-Identifier: MIT
# Tests the exact helper command with synthetic discovery, launch and WinGet.
# It never runs Git, winget or a browser, and never reads/writes actual registry values.
[CmdletBinding()]
param([Parameter(Mandatory=$true)][string] $Helper)
$ErrorActionPreference='Stop'
$line=(Get-Content -LiteralPath $Helper | Where-Object {$_ -match ' -Command "'})
if(@($line).Count -ne 1 -or $line -notmatch ' -Command "(.*)"$'){throw 'Unexpected helper representation'}
$body=$Matches[1]
[scriptblock]::Create($body) | Out-Null # Parse the actual shipped expression.
$needle='& $wg install --id Git.Git --exact --source winget --interactive --no-upgrade'
if($body.Split($needle).Count -ne 2){throw 'Unexpected WinGet command shape'}
$stub=$body.Replace($needle,'Invoke-FakeWinget install --id Git.Git --exact --source winget --interactive --no-upgrade')
$script:mode=''
$script:launch=@()
$script:winget=@()
$script:exitCode=0
function Get-Command {
  [CmdletBinding()]param([string]$Name,[string]$CommandType)
  if($Name -ne 'git.exe'){throw 'Unexpected command discovery'}
  if($script:mode -eq 'ready'){[pscustomobject]@{Source='C:\DG-Synthetic\Git\cmd\git.exe'}}
}
function Get-ItemProperty {
  [CmdletBinding()]param([string]$LiteralPath,[string]$Name)
  if($Name -ne 'InstallPath'){throw 'Unexpected registry read'}
  if($script:mode -eq 'partial'){[pscustomobject]@{InstallPath='C:\DG-Synthetic\Git'}}
}
function Test-Path {
  [CmdletBinding()]param([string]$LiteralPath)
  if($LiteralPath -like '*Microsoft\WindowsApps\winget.exe'){return $script:mode -ne 'missing-winget'}
  if($script:mode -eq 'partial' -and $LiteralPath -eq 'C:\DG-Synthetic\Git\bin\bash.exe'){return $true}
  return $false
}
function Start-Process {
  [CmdletBinding()]param([string]$FilePath)
  $script:launch+=@($FilePath)
}
function Invoke-FakeWinget {
  param([Parameter(ValueFromRemainingArguments=$true)][string[]]$Invocation)
  $script:winget+=@(($Invocation -join ' '))
  $global:LASTEXITCODE=$script:exitCode
}
$results=[ordered]@{}
$original=$env:FREEHAND_BASH
try {
  $env:FREEHAND_BASH=$null
  foreach($case in @('ready','partial','missing-winget','available','cancelled')){
    $script:mode=$case;$script:launch=@();$script:winget=@();$script:exitCode=if($case -eq 'cancelled'){1602}else{0}
    & ([scriptblock]::Create($stub)) *> $null
    $ok=switch($case){
      'ready' { $script:winget.Count -eq 0 -and $script:launch.Count -eq 0 }
      'partial' { $script:winget.Count -eq 0 -and $script:launch.Count -eq 0 }
      'missing-winget' { $script:winget.Count -eq 0 -and $script:launch.Count -eq 1 -and $script:launch[0] -eq 'https://git-scm.com/download/win' }
      default { $script:winget.Count -eq 1 -and $script:winget[0] -eq 'install --id Git.Git --exact --source winget --interactive --no-upgrade' -and $script:launch.Count -eq 0 }
    }
    $results[$case]=[bool]$ok
  }
} finally {$env:FREEHAND_BASH=$original}
$results | ConvertTo-Json
if($results.Values -contains $false){throw 'Synthetic Git setup regressions failed'}
