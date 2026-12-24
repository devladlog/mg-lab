# PPL-36: the two tenant settings that control app creation in Copilot Studio (from Microsoft Learn, Copilot
# Managed Runtime admin overview). NOT run in the episode: both are tenant-wide. Run one only as a tenant admin, on purpose.

# Turn off app creation in Copilot Studio for the whole tenant
pac admin update-tenant-settings --setting-name powerPlatform.powerapps.enableManagedAppsMcsPreview --setting-value 'off'

# Or allow it only for members of a security group (object id of the group)
pac admin update-tenant-settings --setting-name powerPlatform.powerapps.enabledGroupsManagedAppsMcsPreview --setting-value '<security group object id>'

# Copilot Studio reads these when a page loads; open tabs can cache them for up to 15 minutes
