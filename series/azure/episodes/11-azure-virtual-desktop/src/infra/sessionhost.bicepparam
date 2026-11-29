// Values come from the process environment that Deploy-Avd.ps1 sets for one deployment and then
// clears: the registration key and the password are never on a command line or in a file.
using './sessionhost.bicep'

param vmName = readEnvironmentVariable('AVD_VM_NAME', 'avd-desk-0')
param vmSize = readEnvironmentVariable('AVD_VM_SIZE', 'Standard_D2s_v5')
param imageSku = readEnvironmentVariable('AVD_IMAGE_SKU')
param licenseType = readEnvironmentVariable('AVD_LICENSE_TYPE', 'Windows_Client')
param adminPassword = readEnvironmentVariable('AVD_ADMIN_PASSWORD')
param registrationToken = readEnvironmentVariable('AVD_REGISTRATION_TOKEN')
