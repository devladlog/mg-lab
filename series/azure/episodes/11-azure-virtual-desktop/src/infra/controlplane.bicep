// DEVLADLOG Azure #11 - Azure Virtual Desktop, part 1 of 2: the control plane objects.
// Host pool -> application group -> workspace, and the two role assignments a user needs.
// No virtual machine here: these objects cost nothing. Session hosts are in sessionhost.bicep.
targetScope = 'resourceGroup'

@description('Region for the Azure Virtual Desktop objects (metadata) and for the session hosts.')
param location string = resourceGroup().location

@minLength(3)
@maxLength(64)
param hostPoolName string = 'hp-contoso-orderdesk'
param appGroupName string = 'ag-contoso-orderdesk'
param workspaceName string = 'ws-contoso'

@description('Sessions allowed on one session host. Learn: autoscale needs a custom limit, not the default.')
@minValue(1)
@maxValue(50)
param maxSessionLimit int = 4

@description('Object ID of the Microsoft Entra security group (or the one user) that gets the desktop.')
param usersObjectId string

@description('Group for a security group (the default); User when Deploy-Avd.ps1 -UserNamePrefix assigns one existing user.')
@allowed(['Group', 'User'])
param usersPrincipalType string = 'Group'

@description('Object ID of the Azure Virtual Desktop service principal: it must be able to read the host pool before a scaling plan can be attached. Empty = no role here.')
param avdServicePrincipalId string = ''

@description('How long the registration key lives. Learn: 1 to 4 hours is typical for an interactive rollout, 27 days at most.')
param keyLifetime string = 'PT2H'

@description('Leave empty: the default is the deployment time, so every deployment issues a fresh key.')
param baseTime string = utcNow()

@description('Session hosts are Microsoft Entra joined: clients need this property unless single sign-on is configured.')
param customRdpProperty string = 'targetisaadjoined:i:1;'

@description('Attach the scaling plan with autoscale switched on. Off by default: with one host and nobody signed in, autoscale may deallocate it.')
param autoscaleEnabled bool = false

@description('Windows time zone ID for the scaling plan schedule.')
param timeZone string = 'GMT Standard Time'

param tags object = {
  workload: 'contoso-order-desk'
  environment: 'lab'
}

// Built-in roles (IDs from Learn, "Azure built-in roles").
var desktopVirtualizationUser = '1d18fff3-a72a-46b5-b4a9-0b38a3cd7e63'
var virtualMachineUserLogin = 'fb879df8-f326-4884-b1cf-06f3ad86be52'
var powerOnOffContributor = '40c5ff49-9181-41f8-ae61-143b0e78555e'

resource hostPool 'Microsoft.DesktopVirtualization/hostPools@2024-04-03' = {
  name: hostPoolName
  location: location
  tags: tags
  properties: {
    friendlyName: 'Contoso order desk'
    description: 'Pooled Windows 11 desktops for the order desk team'
    hostPoolType: 'Pooled'
    loadBalancerType: 'BreadthFirst'
    maxSessionLimit: maxSessionLimit
    preferredAppGroupType: 'Desktop'
    validationEnvironment: false
    startVMOnConnect: false
    customRdpProperty: customRdpProperty
    registrationInfo: {
      expirationTime: dateTimeAdd(baseTime, keyLifetime)
      registrationTokenOperation: 'Update'
    }
  }
}

resource appGroup 'Microsoft.DesktopVirtualization/applicationGroups@2024-04-03' = {
  name: appGroupName
  location: location
  tags: tags
  properties: {
    friendlyName: 'Order desk desktop'
    applicationGroupType: 'Desktop'
    hostPoolArmPath: hostPool.id
  }
}

resource workspace 'Microsoft.DesktopVirtualization/workspaces@2024-04-03' = {
  name: workspaceName
  location: location
  tags: tags
  properties: {
    friendlyName: 'Contoso'
    applicationGroupReferences: [appGroup.id]
  }
}

// Who sees the desktop in Windows App: Desktop Virtualization User, on the application group.
resource desktopUsers 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  scope: appGroup
  name: guid(appGroup.id, usersObjectId, desktopVirtualizationUser)
  properties: {
    principalId: usersObjectId
    principalType: usersPrincipalType
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', desktopVirtualizationUser)
  }
}

// Who may sign in to a Microsoft Entra joined VM: Virtual Machine User Login.
// Learn recommends the resource group, with the same group as the application group.
resource vmLogin 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(resourceGroup().id, usersObjectId, virtualMachineUserLogin)
  properties: {
    principalId: usersObjectId
    principalType: usersPrincipalType
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', virtualMachineUserLogin)
  }
}

// Attaching a scaling plan fails unless the service can read the host pool ("unable to access host pool").
// This resource group role is enough to attach it; autoscale itself needs the subscription scope (below).
resource avdPowerOnOff 'Microsoft.Authorization/roleAssignments@2022-04-01' = if (!empty(avdServicePrincipalId)) {
  name: guid(resourceGroup().id, avdServicePrincipalId, powerOnOffContributor)
  properties: {
    principalId: avdServicePrincipalId
    principalType: 'ServicePrincipal'
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', powerOnOffContributor)
    description: 'DEVLADLOG Azure 11: lets Azure Virtual Desktop read the host pool so the scaling plan can be attached.'
  }
}

// Autoscale (power management). Learn: the Azure Virtual Desktop service principal needs
// Desktop Virtualization Power On Off Contributor on the SUBSCRIPTION; Deploy-Avd.ps1 grants it.
resource scalingPlan 'Microsoft.DesktopVirtualization/scalingPlans@2024-04-03' = {
  name: 'sp-contoso-orderdesk'
  dependsOn: [avdPowerOnOff]
  location: location
  tags: tags
  properties: {
    friendlyName: 'Order desk working hours'
    hostPoolType: 'Pooled'
    timeZone: timeZone
    exclusionTag: 'excludeFromScaling' // hosts with this tag keep their power state and drain mode
    hostPoolReferences: [
      {
        hostPoolArmPath: hostPool.id
        scalingPlanEnabled: autoscaleEnabled
      }
    ]
    schedules: [
      {
        name: 'weekdays'
        daysOfWeek: ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
        rampUpStartTime: { hour: 7, minute: 0 }
        rampUpLoadBalancingAlgorithm: 'BreadthFirst'
        rampUpMinimumHostsPct: 20
        rampUpCapacityThresholdPct: 60
        peakStartTime: { hour: 9, minute: 0 }
        peakLoadBalancingAlgorithm: 'BreadthFirst'
        rampDownStartTime: { hour: 18, minute: 0 }
        rampDownLoadBalancingAlgorithm: 'DepthFirst'
        rampDownMinimumHostsPct: 10
        rampDownCapacityThresholdPct: 90
        rampDownForceLogoffUsers: false
        rampDownStopHostsWhen: 'ZeroSessions'
        rampDownWaitTimeMinutes: 30
        rampDownNotificationMessage: 'This desktop shuts down in 30 minutes. Save your work.'
        offPeakStartTime: { hour: 20, minute: 0 }
        offPeakLoadBalancingAlgorithm: 'DepthFirst'
      }
    ]
  }
}

output hostPoolName string = hostPool.name
output appGroupName string = appGroup.name
output workspaceName string = workspace.name
output scalingPlanName string = scalingPlan.name
