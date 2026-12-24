using 'main.bicep'

param prefix = 'contoso-rai'
param developerPrincipalId = '00000000-0000-0000-0000-000000000000' // replace with: az ad signed-in-user show --query id -o tsv
param developerPrincipalType = 'User'
param contentSafetySku = 'F0'
param chatSku = 'GlobalStandard' // DataZoneStandard needs Data Zone quota for gpt-5-mini; the lab subscription had none (limit 0 in Sweden Central)
