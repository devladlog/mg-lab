// DEVLADLOG Azure #11 - Azure Virtual Desktop, part 2 of 2: one session host.
// A private subnet with a NAT gateway, a Windows 11 Enterprise multi-session VM with no public
// address, joined to Microsoft Entra ID, then registered to the host pool with a short-lived key.
targetScope = 'resourceGroup'

param location string = resourceGroup().location

@description('Also the Windows computer name and the Microsoft Entra device name: 15 characters at most.')
@minLength(3)
@maxLength(15)
param vmName string = 'avd-desk-0'

@description('Lab size. Learn: four cores are the lowest recommended number for a stable multi-session VM, so use Standard_D4s_v5 or larger for real users.')
param vmSize string = 'Standard_D2s_v5'

@description('A Windows 11 Enterprise multi-session SKU of the windows-11 offer, for example win11-24h2-avd. Deploy-Avd.ps1 picks the newest one the region lists.')
param imageSku string

@description('Windows_Client applies the Windows licence that eligible Azure Virtual Desktop users already have. None bills Windows with the VM.')
@allowed(['Windows_Client', 'None'])
param licenseType string = 'Windows_Client'

param adminUsername string = 'avdlocaladmin'

@description('Local administrator password. Deploy-Avd.ps1 generates one and does not keep it.')
@secure()
param adminPassword string

@description('Host pool registration key. Deploy-Avd.ps1 asks the host pool for it; it is never written to a file.')
@secure()
param registrationToken string

param vnetAddressPrefix string = '10.62.0.0/24'
param hostsSubnetPrefix string = '10.62.0.0/26'

param tags object = {
  workload: 'contoso-order-desk'
  environment: 'lab'
}

// No rules of our own: the default rules already deny everything inbound from the internet.
// Learn: Azure Virtual Desktop uses a reverse connection, so no inbound port is needed.
resource nsg 'Microsoft.Network/networkSecurityGroups@2024-05-01' = {
  name: 'nsg-avd-hosts'
  location: location
  tags: tags
  properties: {
    securityRules: []
  }
}

resource natIp 'Microsoft.Network/publicIPAddresses@2024-05-01' = {
  name: 'pip-ng-avd'
  location: location
  tags: tags
  sku: { name: 'Standard' }
  properties: {
    publicIPAllocationMethod: 'Static'
    publicIPAddressVersion: 'IPv4'
  }
}

// Session hosts only call out (TCP 443 to the service, to Microsoft Entra ID and for the agent download).
resource natGateway 'Microsoft.Network/natGateways@2024-05-01' = {
  name: 'ng-avd'
  location: location
  tags: tags
  sku: { name: 'Standard' }
  properties: {
    idleTimeoutInMinutes: 4
    publicIpAddresses: [{ id: natIp.id }]
  }
}

resource vnet 'Microsoft.Network/virtualNetworks@2024-05-01' = {
  name: 'vnet-avd'
  location: location
  tags: tags
  properties: {
    addressSpace: { addressPrefixes: [vnetAddressPrefix] }
    subnets: [
      {
        name: 'hosts'
        properties: {
          addressPrefix: hostsSubnetPrefix
          defaultOutboundAccess: false // a private subnet: outbound only through the NAT gateway
          natGateway: { id: natGateway.id }
          networkSecurityGroup: { id: nsg.id }
        }
      }
    ]
  }
}

resource nic 'Microsoft.Network/networkInterfaces@2024-05-01' = {
  name: 'nic-${vmName}'
  location: location
  tags: tags
  properties: {
    ipConfigurations: [
      {
        name: 'ipconfig1'
        properties: {
          privateIPAllocationMethod: 'Dynamic'
          subnet: { id: vnet.properties.subnets[0].id } // no publicIPAddress: the host has none
        }
      }
    ]
  }
}

resource vm 'Microsoft.Compute/virtualMachines@2024-07-01' = {
  name: vmName
  location: location
  tags: tags
  identity: { type: 'SystemAssigned' } // the Microsoft Entra join extension needs it
  properties: {
    licenseType: licenseType == 'None' ? null : licenseType
    hardwareProfile: { vmSize: vmSize }
    storageProfile: {
      imageReference: {
        publisher: 'MicrosoftWindowsDesktop'
        offer: 'windows-11'
        sku: imageSku
        version: 'latest'
      }
      osDisk: {
        createOption: 'FromImage'
        deleteOption: 'Delete'
        managedDisk: { storageAccountType: 'StandardSSD_LRS' }
      }
    }
    osProfile: {
      computerName: vmName
      adminUsername: adminUsername
      adminPassword: adminPassword
    }
    networkProfile: {
      networkInterfaces: [{ id: nic.id, properties: { deleteOption: 'Delete' } }]
    }
    securityProfile: {
      securityType: 'TrustedLaunch'
      uefiSettings: { secureBootEnabled: true, vTpmEnabled: true }
    }
    diagnosticsProfile: { bootDiagnostics: { enabled: true } }
  }
}

// Learn: Microsoft Entra joined session hosts are only supported through this extension.
resource entraJoin 'Microsoft.Compute/virtualMachines/extensions@2024-07-01' = {
  parent: vm
  name: 'AADLoginForWindows'
  location: location
  tags: tags
  properties: {
    publisher: 'Microsoft.Azure.ActiveDirectory'
    type: 'AADLoginForWindows'
    typeHandlerVersion: '1.0'
    autoUpgradeMinorVersion: true
  }
}

// Join first, then install the agent and the boot loader with the registration key (Learn's order).
resource register 'Microsoft.Compute/virtualMachines/runCommands@2024-07-01' = {
  parent: vm
  name: 'register-session-host'
  location: location
  tags: tags
  dependsOn: [entraJoin]
  properties: {
    source: { script: loadTextContent('../Install-AvdAgent.ps1') }
    protectedParameters: [{ name: 'RegistrationToken', value: registrationToken }]
    timeoutInSeconds: 1800
    treatFailureAsDeploymentFailure: true
  }
}

output vmName string = vm.name
output privateIp string = nic.properties.ipConfigurations[0].properties.privateIPAddress
