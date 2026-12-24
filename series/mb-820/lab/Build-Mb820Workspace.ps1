<#
.SYNOPSIS
  Assembles the Contoso Equipment Rental AL workspace as it stands at the end of an MB-820 episode.

.DESCRIPTION
  Each episode folder of this series keeps its AL code in src/al as a delta: new or changed files, plus an optional
  _remove.txt that lists relative paths to delete. This script copies the deltas of episodes 02 to -UpTo, in order,
  into one working folder: the solution as it stands at the end of that episode. Open the folder in Visual Studio
  Code with the AL Language extension, set environmentName in each project's .vscode/launch.json to your own
  sandbox, and download the symbols.

  Works in PowerShell 7 and Windows PowerShell 5.1. It reads only this repository and writes only the -Target folder.

.EXAMPLE
  pwsh -File series/mb-820/lab/Build-Mb820Workspace.ps1 -UpTo 2 -Target ./mb820-ws
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)][int] $UpTo,
    [string] $Target = (Join-Path (Get-Location) 'mb820-ws'),
    [switch] $Clean
)
$ErrorActionPreference = 'Stop'
$episodes = Join-Path (Split-Path -Parent $PSScriptRoot) 'episodes'

if ($Clean -and (Test-Path -LiteralPath $Target)) {
    # keep the symbol caches the AL extension downloaded; replace everything else
    Get-ChildItem -LiteralPath $Target -Recurse -File -Force |
        Where-Object { $_.FullName -notmatch '[\\/]\.alpackages[\\/]' } | Remove-Item -Force
}
New-Item -ItemType Directory -Path $Target -Force | Out-Null

$folders = Get-ChildItem -LiteralPath $episodes -Directory | Where-Object { $_.Name -match '^\d\d-' } | Sort-Object Name
foreach ($ep in $folders) {
    if ([int]$ep.Name.Substring(0, 2) -gt $UpTo) { break }
    $src = [IO.Path]::Combine($ep.FullName, 'src', 'al')
    if (-not (Test-Path -LiteralPath $src)) { continue }
    $rm = Join-Path $src '_remove.txt'
    if (Test-Path -LiteralPath $rm) {
        foreach ($line in Get-Content -LiteralPath $rm) {
            $rel = $line.Trim()
            if ($rel -and -not $rel.StartsWith('#')) {
                $path = Join-Path $Target $rel
                if (Test-Path -LiteralPath $path) { Remove-Item -LiteralPath $path -Recurse -Force }
            }
        }
    }
    Get-ChildItem -LiteralPath $src -Recurse -File -Force | Where-Object { $_.Name -ne '_remove.txt' } | ForEach-Object {
        $rel = $_.FullName.Substring($src.Length).TrimStart('\', '/')
        $dest = Join-Path $Target $rel
        New-Item -ItemType Directory -Path (Split-Path -Parent $dest) -Force | Out-Null
        Copy-Item -LiteralPath $_.FullName -Destination $dest -Force
    }
}

"Workspace for episode {0:00}: {1}" -f $UpTo, (Resolve-Path -LiteralPath $Target)
Get-ChildItem -LiteralPath $Target -Directory | Where-Object { Test-Path (Join-Path $_.FullName 'app.json') } | ForEach-Object {
    $m = Get-Content -LiteralPath (Join-Path $_.FullName 'app.json') -Raw | ConvertFrom-Json
    "  {0,-32} {1,-12} {2} AL files" -f $m.name, $m.version, @(Get-ChildItem -LiteralPath $_.FullName -Recurse -Filter *.al).Count
}
