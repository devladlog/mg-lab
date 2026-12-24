using 'main.bicep'

param prefix = 'contoso-agent'
param developerPrincipalId = '00000000-0000-0000-0000-000000000000' // replace with: az ad signed-in-user show --query id -o tsv
param developerPrincipalType = 'User'
param chatSku = 'GlobalStandard' // DataZoneStandard needs Data Zone quota for gpt-5-mini; the lab subscription had none (the episode article)
param chatCapacity = 20
