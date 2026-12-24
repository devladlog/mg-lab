using 'main.bicep'

param prefix = 'contoso-rag'
param developerPrincipalId = '00000000-0000-0000-0000-000000000000' // replace with: az ad signed-in-user show --query id -o tsv
param developerPrincipalType = 'User'
param searchSku = 'basic'
param embeddingSku = 'DataZoneStandard' // text-embedding-3-small has no regional Standard SKU in swedencentral (only GlobalStandard / DataZoneStandard)
param chatSku = 'GlobalStandard' // DataZoneStandard needs Data Zone quota for gpt-5-mini; the lab subscription had none (limit 0)
