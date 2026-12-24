# AB-900 Exam Prep #2: the tenant's licences, read with Microsoft Graph PowerShell. Read-only.
# Needs PowerShell 7 and the Microsoft.Graph.Identity.DirectoryManagement module:
#   Install-Module Microsoft.Graph.Identity.DirectoryManagement -Scope CurrentUser
# The first sign-in may ask an admin to consent to the Microsoft Graph Command Line Tools app: that is a tenant change.
# Prints part numbers, status and counts only (no SKU, account or tenant ids).
param(
    # Part numbers of the base product whose service plans you want to see
    [string[]] $BaseSku = @('O365_BUSINESS_ESSENTIALS', 'SMB_BUSINESS_ESSENTIALS', 'O365_BUSINESS_PREMIUM')
)
Connect-MgGraph -Scopes 'LicenseAssignment.Read.All' -NoWelcome

# Every product the tenant subscribes to: status, units enabled and assigned
Get-MgSubscribedSku -All | Sort-Object SkuPartNumber |
    Format-Table SkuPartNumber, CapabilityStatus, ConsumedUnits, @{ n = 'Enabled'; e = { $_.PrepaidUnits.Enabled } } -AutoSize

# The service plans inside the base product: each one a switch per user (Licenses and apps)
$base = Get-MgSubscribedSku -All | Where-Object SkuPartNumber -in $BaseSku
$base.ServicePlans | Sort-Object ServicePlanName | Format-Table ServicePlanName, ProvisioningStatus, AppliesTo -AutoSize

Disconnect-MgGraph | Out-Null
