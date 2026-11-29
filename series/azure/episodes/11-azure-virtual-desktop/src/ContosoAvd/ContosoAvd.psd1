@{
    RootModule           = 'ContosoAvd.psm1'
    ModuleVersion        = '1.0.0'
    GUID                 = '00000000-0000-0000-0000-000000000011'
    Author               = 'Momento Galatico'
    CompanyName          = 'Momento Galatico'
    Copyright            = '(c) Momento Galatico. MIT licence.'
    Description          = 'DEVLADLOG Azure #11: deploy, check, drain and remove an Azure Virtual Desktop host pool through the Azure CLI.'
    PowerShellVersion    = '7.2'
    CompatiblePSEditions = @('Core')
    FormatsToProcess     = @('ContosoAvd.format.ps1xml')
    FunctionsToExport    = @(
        'Get-AvdHostPool', 'Get-AvdSessionHost', 'Get-AvdSessionHostHealth', 'Get-AvdScalingPlan', 'Set-AvdDrainMode', 'Test-AvdChain',
        'Add-AvdGroupMember', 'Invoke-AvdDeployment', 'Remove-AvdDeployment'
    )
    CmdletsToExport      = @()
    VariablesToExport    = @()
    AliasesToExport      = @()
}
