<#
.SYNOPSIS
  PPL-40, read only: which environment new SharePoint custom forms are saved to.
.DESCRIPTION
  Windows PowerShell 5.1 with Microsoft.PowerApps.Administration.PowerShell, signed in with an admin account
  (Add-PowerAppsAccount). Prints only the display name and whether it is the default environment: never an
  environment id, tenant id or URL. Changes nothing (the Set-/Reset- cmdlets are named in the episode, not run).
#>
[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'

$designated = Get-AdminPowerAppSharepointFormEnvironment
# The cmdlet returns the designated environment's name (an id); resolve it to a display name before printing.
$name = if ($designated.EnvironmentName) { $designated.EnvironmentName } else { [string]$designated }
$env = Get-AdminPowerAppEnvironment -EnvironmentName $name

[pscustomobject]@{
    'SharePoint forms are saved to' = $env.DisplayName
    'Is default environment'        = [bool]$env.IsDefault
} | Format-List
