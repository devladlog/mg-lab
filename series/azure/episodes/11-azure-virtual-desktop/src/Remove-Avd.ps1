#Requires -Version 7.2
<#
.SYNOPSIS
The one tear-down script: nothing of the demo is left, in Azure or in Microsoft Entra ID.
.DESCRIPTION
Deletes the resource group (only if Deploy-Avd.ps1 tagged it), then the Microsoft Entra device
objects of its session hosts (they live in Microsoft Entra ID, not in the resource group), the
autoscale role assignment this demo made on the subscription, and the demo group.
Prints what is left at the end: the last four lines must say False, 0, False, False.
.EXAMPLE
./src/Remove-Avd.ps1 rg-contoso-azure-11
#>
[CmdletBinding(SupportsShouldProcess)]
param(
    [Parameter(Mandatory, Position = 0)] [string] $ResourceGroup,
    [string[]] $VmName = @('avd-desk-0'),
    [string] $UsersGroupName = 'sg-contoso-order-desk',
    [switch] $Force
)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'ContosoAvd') -Force
Remove-AvdDeployment @PSBoundParameters
