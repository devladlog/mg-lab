<#
.SYNOPSIS
  Gives each Contoso app in an MB-820 workspace its own app id, and points every reference at it.

.DESCRIPTION
  The repository keeps the all-zero placeholder GUID in every app.json. Run this script after
  Build-Mb820Workspace.ps1. In each project folder's app.json, every "id" is set from the app name that follows it:
  the app's own id, and the ids in "dependencies" and "internalsVisibleTo". New ids come from New-Guid and are kept
  in -IdsFile, so later runs (for later episodes) reuse the same ids and your sandbox keeps seeing the same apps.
  An id you already set yourself is kept. The default -IdsFile sits next to the workspace folder, outside it, so
  Build-Mb820Workspace.ps1 -Clean doesn't remove it. References to apps outside the workspace stay as they are.

  Works in PowerShell 7 and Windows PowerShell 5.1. It changes only app.json files in -Workspace and writes -IdsFile.

.EXAMPLE
  pwsh -File series/mb-820/lab/Set-ContosoAppIds.ps1 -Workspace ./mb820-ws
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string] $Workspace,
    [string] $IdsFile
)
$ErrorActionPreference = 'Stop'
$ws = (Resolve-Path -LiteralPath $Workspace).Path.TrimEnd('\', '/')
if (-not $IdsFile) { $IdsFile = $ws + '.app-ids.json' }
$zero = '00000000-0000-0000-0000-000000000000'
$utf8 = New-Object System.Text.UTF8Encoding $false

$ids = [ordered]@{}
if (Test-Path -LiteralPath $IdsFile) {
    (Get-Content -LiteralPath $IdsFile -Raw | ConvertFrom-Json).PSObject.Properties | ForEach-Object { $ids[$_.Name] = $_.Value }
}

$files = @(Get-ChildItem -LiteralPath $ws -Directory | ForEach-Object { Join-Path $_.FullName 'app.json' } |
    Where-Object { Test-Path -LiteralPath $_ })
if ($files.Count -eq 0) { throw "No project with an app.json under $ws" }

# First pass: each app's own id. Keep the stored one, or one you set yourself; replace the placeholder.
foreach ($f in $files) {
    $m = Get-Content -LiteralPath $f -Raw | ConvertFrom-Json
    if (-not $ids.Contains($m.name)) {
        if ($m.id -and $m.id -ne $zero) { $ids[$m.name] = $m.id } else { $ids[$m.name] = [guid]::NewGuid().ToString() }
    }
}

# Second pass: rewrite every "id" from the "name" that follows it, keeping the file's own layout.
$idPattern = [regex]'("id"\s*:\s*")([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12})(")'
$namePattern = [regex]'"name"\s*:\s*"([^"]+)"'
foreach ($f in $files) {
    $text = [IO.File]::ReadAllText($f)
    $evaluator = {
        param($match)
        $name = $namePattern.Match($text, $match.Index + $match.Length).Groups[1].Value
        if ($name -and $ids.Contains($name)) { $match.Groups[1].Value + $ids[$name] + $match.Groups[3].Value }
        else { $match.Value }
    }
    $out = $idPattern.Replace($text, [System.Text.RegularExpressions.MatchEvaluator]$evaluator)
    if ($out -ne $text) { [IO.File]::WriteAllText($f, $out, $utf8) }
}

[IO.File]::WriteAllText($IdsFile, (($ids | ConvertTo-Json) + [Environment]::NewLine), $utf8)
"App ids for {0} (kept in {1}):" -f $ws, $IdsFile
foreach ($k in $ids.Keys) { "  {0,-32} {1}" -f $k, $ids[$k] }
