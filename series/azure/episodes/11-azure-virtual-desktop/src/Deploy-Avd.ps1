#Requires -Version 7.2
<#
.SYNOPSIS
Deploys Azure Virtual Desktop for the Contoso order desk into one resource group.
.DESCRIPTION
Needs the Azure CLI, signed in (az login) with Owner on the subscription and the right to create a
group and delete devices in Microsoft Entra ID. Bicep comes with the Azure CLI.
The default size, Standard_D2s_v5, is for a lab with no users: Learn recommends four cores or more for multi-session.
Shows no subscription ID, tenant ID, resource ID or account name.
.EXAMPLE
./src/Deploy-Avd.ps1 rg-contoso-azure-11
.EXAMPLE
./src/Deploy-Avd.ps1 rg-contoso-azure-11 -PreflightOnly      # checks only, creates nothing
.EXAMPLE
./src/Deploy-Avd.ps1 rg-contoso-azure-11 -VmSize Standard_D2s_v4 -UserNamePrefix alex.demo   # recording: no Dsv5 quota, one existing user, no group
.EXAMPLE
./src/Deploy-Avd.ps1 rg-contoso-azure-11 -VmSize Standard_D4s_v5 -EnableAutoscale   # real users: four cores, autoscale on
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory, Position = 0)] [string] $ResourceGroup,
    [string] $Location = 'westeurope',
    [ValidateLength(3, 15)] [string] $VmName = 'avd-desk-0',
    [string] $VmSize = 'Standard_D2s_v5',
    [string] $ImageSku,
    [ValidateSet('Windows_Client', 'None')] [string] $LicenseType = 'Windows_Client',
    [ValidateRange(1, 50)] [int] $MaxSessionLimit = 4,
    [string] $UsersGroupName = 'sg-contoso-order-desk',
    [string] $UserNamePrefix,
    [switch] $EnableAutoscale,
    [switch] $PreflightOnly,
    [switch] $SkipRestart
)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'ContosoAvd') -Force
Invoke-AvdDeployment @PSBoundParameters
