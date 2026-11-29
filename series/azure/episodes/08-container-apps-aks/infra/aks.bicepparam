using 'aks.bicep'

param acrName = readEnvironmentVariable('ACR_NAME')
// deploy-aks.sh passes NODE_VM_SIZE on; the default is the template's own
param nodeVmSize = readEnvironmentVariable('NODE_VM_SIZE', 'Standard_D4as_v6')
