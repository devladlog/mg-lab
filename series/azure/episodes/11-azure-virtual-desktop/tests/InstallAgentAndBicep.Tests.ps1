# Pester 5+ tests for src/Install-AvdAgent.ps1 (runs inside the session host) and for the two Bicep templates.
# The agent script is dot-sourced, so nothing is downloaded or installed; the templates are compiled with bicep.
# Run: pwsh -NoProfile -Command "Invoke-Pester ./tests -Output Detailed"

BeforeAll {
    $root = Split-Path $PSScriptRoot -Parent
    $script:AgentScript = Join-Path $root 'src/Install-AvdAgent.ps1'
    $script:Infra = Join-Path $root 'src/infra'
    $script:Bicep = (Get-Command bicep -ErrorAction SilentlyContinue).Source
    if (-not $script:Bicep -and $env:USERPROFILE) {
        $copy = Join-Path $env:USERPROFILE '.azure/bin/bicep.exe'   # the Azure CLI's managed copy on Windows
        if (Test-Path $copy) { $script:Bicep = $copy }
    }
    function Build-Template([string] $Name) {
        $json = & $script:Bicep build (Join-Path $script:Infra $Name) --stdout
        if ($LASTEXITCODE -ne 0) { throw "bicep build $Name failed" }
        return ($json | Out-String | ConvertFrom-Json -Depth 50)
    }
    function Get-Resource($Template, [string] $Type) {
        @($Template.resources.PSObject.Properties.Value | Where-Object { $_.type -eq $Type })
    }
}

Describe 'Install-AvdAgent.ps1 (inside the session host)' {
    BeforeAll {
        . $script:AgentScript -RegistrationToken 'unused-when-dot-sourced' -WorkDir $TestDrive   # SystemRoot exists only on Windows
    }

    It 'recognises a Windows Installer package by its first eight bytes, and an error page as not one' {
        $msi = Join-Path $TestDrive 'ok.msi'
        [IO.File]::WriteAllBytes($msi, [byte[]](0xD0, 0xCF, 0x11, 0xE0, 0xA1, 0xB1, 0x1A, 0xE1, 0, 0))
        $html = Join-Path $TestDrive 'error.msi'
        Set-Content -Path $html -Value '<html>404</html>'
        Test-MsiFile -Path $msi | Should -BeTrue
        Test-MsiFile -Path $html | Should -BeFalse
    }

    It 'does nothing on a host that is already registered' {
        Mock Test-AgentRegistered { $true }
        Mock Save-Installer {}
        Mock Install-Msi {}
        Invoke-Registration -Token 't' -Directory $TestDrive | Should -Be 'Already registered to a host pool: nothing to do.'
        Should -Invoke Save-Installer -Times 0
        Should -Invoke Install-Msi -Times 0
    }

    It 'stops before installing anything when the VM is not joined to Microsoft Entra ID' {
        Mock Test-AgentRegistered { $false }
        Mock Test-EntraJoined { $false }
        Mock Save-Installer {}
        { Invoke-Registration -Token 't' -Directory $TestDrive } | Should -Throw '*not joined to Microsoft Entra ID*'
        Should -Invoke Save-Installer -Times 0
    }

    It 'installs the agent with the key first, then the boot loader without it (the order on Learn)' {
        $script:order = @()
        Mock Test-AgentRegistered { $false }
        Mock Test-EntraJoined { $true }
        Mock Save-Installer {}
        Mock Install-Msi { $script:order += [pscustomobject]@{ File = Split-Path $Path -Leaf; Property = $Property -join ' ' } }
        Mock Wait-AgentRegistered { $true }
        $out = Invoke-Registration -Token 'key-123' -Directory $TestDrive
        $script:order.File | Should -Be @('RDAgent.msi', 'RDAgentBootLoader.msi')
        $script:order[0].Property | Should -Be 'REGISTRATIONTOKEN=key-123'
        $script:order[1].Property | Should -BeNullOrEmpty
        Should -Invoke Save-Installer -Times 1 -ParameterFilter { $Uri -eq 'https://go.microsoft.com/fwlink/?linkid=2310011' }
        Should -Invoke Save-Installer -Times 1 -ParameterFilter { $Uri -eq 'https://go.microsoft.com/fwlink/?linkid=2311028' }
        $out[-1] | Should -Be 'The agent reports IsRegistered = 1.'
    }

    It 'treats msiexec 3010 (restart needed) as success, fails on anything else, and never writes a verbose log' {
        $file = Join-Path $TestDrive 'RDAgent.msi'
        Mock Start-Process { $script:msiArgs = $ArgumentList; [pscustomobject]@{ ExitCode = 3010 } }
        { Install-Msi -Path $file -Property 'REGISTRATIONTOKEN=k' } | Should -Not -Throw
        $script:msiArgs | Should -Contain '/lwe'
        $script:msiArgs | Should -Not -Contain '/l*v'
        Mock Start-Process { [pscustomobject]@{ ExitCode = 1603 } }
        { Install-Msi -Path $file } | Should -Throw '*exit code 1603*'
    }
}

Describe 'Bicep templates' -Skip:(-not (Get-Command bicep -ErrorAction SilentlyContinue) -and -not ($env:USERPROFILE -and (Test-Path (Join-Path $env:USERPROFILE '.azure/bin/bicep.exe')))) {
    BeforeAll {
        $script:cp = Build-Template 'controlplane.bicep'
        $script:sh = Build-Template 'sessionhost.bicep'
    }

    It 'lints clean with the rules in bicepconfig.json' {
        foreach ($name in 'controlplane.bicep', 'sessionhost.bicep') {
            $out = & $script:Bicep lint (Join-Path $script:Infra $name) 2>&1 | Out-String
            $LASTEXITCODE | Should -Be 0
            $out | Should -Not -Match 'Warning|Error'
        }
    }

    It 'control plane: pooled host pool with a set session limit, desktop app group, workspace that lists it' {
        $pool = (Get-Resource $script:cp 'Microsoft.DesktopVirtualization/hostPools')[0].properties
        $pool.hostPoolType | Should -Be 'Pooled'
        $pool.maxSessionLimit | Should -Be "[parameters('maxSessionLimit')]"
        $script:cp.parameters.maxSessionLimit.defaultValue | Should -Be 4
        $script:cp.parameters.customRdpProperty.defaultValue | Should -Match 'targetisaadjoined:i:1'
        (Get-Resource $script:cp 'Microsoft.DesktopVirtualization/applicationGroups')[0].properties.applicationGroupType | Should -Be 'Desktop'
        "$((Get-Resource $script:cp 'Microsoft.DesktopVirtualization/workspaces')[0].properties.applicationGroupReferences)" | Should -Match 'applicationGroups'
    }

    It 'control plane: the users group gets Desktop Virtualization User and Virtual Machine User Login' {
        $roles = @((Get-Resource $script:cp 'Microsoft.Authorization/roleAssignments').properties | Where-Object { $_.principalType -ne 'ServicePrincipal' })
        @($roles).Count | Should -Be 2
        ($roles.principalType | Select-Object -Unique) | Should -Be "[parameters('usersPrincipalType')]"
        $script:cp.parameters.usersPrincipalType.defaultValue | Should -Be 'Group'
        $script:cp.parameters.usersPrincipalType.allowedValues | Should -Be @('Group', 'User')
        $script:cp.variables.desktopVirtualizationUser | Should -Be '1d18fff3-a72a-46b5-b4a9-0b38a3cd7e63'
        $script:cp.variables.virtualMachineUserLogin | Should -Be 'fb879df8-f326-4884-b1cf-06f3ad86be52'
    }

    It 'control plane: the service may read the host pool before the scaling plan is attached (resource group role, optional)' {
        $power = @((Get-Resource $script:cp 'Microsoft.Authorization/roleAssignments') | Where-Object { $_.properties.principalType -eq 'ServicePrincipal' })
        $power.Count | Should -Be 1
        "$($power[0].properties.roleDefinitionId)" | Should -Match "variables\('powerOnOffContributor'\)"
        "$($power[0].condition)" | Should -Match 'avdServicePrincipalId'
        $script:cp.variables.powerOnOffContributor | Should -Be '40c5ff49-9181-41f8-ae61-143b0e78555e'
    }

    It 'control plane: scaling plan attached, autoscale off unless asked, with the exclusion tag' {
        $plan = (Get-Resource $script:cp 'Microsoft.DesktopVirtualization/scalingPlans')[0].properties
        $plan.hostPoolType | Should -Be 'Pooled'
        $plan.exclusionTag | Should -Be 'excludeFromScaling'
        $plan.hostPoolReferences[0].scalingPlanEnabled | Should -Be "[parameters('autoscaleEnabled')]"
        $script:cp.parameters.autoscaleEnabled.defaultValue | Should -BeFalse
        $plan.schedules[0].rampDownForceLogoffUsers | Should -BeFalse
    }

    It 'session host: private address only, private subnet behind a NAT gateway, no inbound rule' {
        (Get-Resource $script:sh 'Microsoft.Network/networkInterfaces')[0].properties.ipConfigurations[0].properties.PSObject.Properties.Name | Should -Not -Contain 'publicIPAddress'
        $subnet = (Get-Resource $script:sh 'Microsoft.Network/virtualNetworks')[0].properties.subnets[0].properties
        $subnet.defaultOutboundAccess | Should -BeFalse
        "$($subnet.natGateway.id)" | Should -Match 'natGateways'
        @((Get-Resource $script:sh 'Microsoft.Network/networkSecurityGroups')[0].properties.securityRules).Count | Should -Be 0
    }

    It 'session host: Trusted Launch, Windows licence benefit, lab size, secrets as secure parameters' {
        $vm = (Get-Resource $script:sh 'Microsoft.Compute/virtualMachines')[0]
        $vm.properties.securityProfile.securityType | Should -Be 'TrustedLaunch'
        $vm.identity.type | Should -Be 'SystemAssigned'
        $script:sh.parameters.licenseType.defaultValue | Should -Be 'Windows_Client'
        $script:sh.parameters.vmSize.defaultValue | Should -Be 'Standard_D2s_v5'
        $script:sh.parameters.adminPassword.type | Should -Be 'securestring'
        $script:sh.parameters.registrationToken.type | Should -Be 'securestring'
        $vm.properties.storageProfile.imageReference.offer | Should -Be 'windows-11'
    }

    It 'session host: Entra join extension first, then the Run Command with the key as a protected parameter' {
        $ext = (Get-Resource $script:sh 'Microsoft.Compute/virtualMachines/extensions')[0]
        $ext.properties.type | Should -Be 'AADLoginForWindows'
        $run = (Get-Resource $script:sh 'Microsoft.Compute/virtualMachines/runCommands')[0]
        "$($run.dependsOn)" | Should -Match 'entraJoin|AADLoginForWindows'
        $run.properties.protectedParameters[0].name | Should -Be 'RegistrationToken'
        $run.properties.PSObject.Properties.Name | Should -Not -Contain 'parameters'
        $run.properties.source.script | Should -Be "[variables('`$fxv#0')]"
        $script:sh.variables.'$fxv#0' | Should -Match 'REGISTRATIONTOKEN='   # Install-AvdAgent.ps1, embedded by loadTextContent
        $run.properties.treatFailureAsDeploymentFailure | Should -BeTrue
    }

    It 'the parameter file takes the secrets from the environment, so they are never in a file or on a command line' {
        $env:AVD_IMAGE_SKU = 'win11-25h2-avd'; $env:AVD_ADMIN_PASSWORD = 'test-only'; $env:AVD_REGISTRATION_TOKEN = 'test-only'
        try {
            $out = & $script:Bicep build-params (Join-Path $script:Infra 'sessionhost.bicepparam') --stdout | Out-String | ConvertFrom-Json
            $LASTEXITCODE | Should -Be 0
            $values = $out.parametersJson | ConvertFrom-Json
            $values.parameters.imageSku.value | Should -Be 'win11-25h2-avd'
            $values.parameters.vmSize.value | Should -Be 'Standard_D2s_v5'
        }
        finally { Remove-Item Env:AVD_IMAGE_SKU, Env:AVD_ADMIN_PASSWORD, Env:AVD_REGISTRATION_TOKEN -ErrorAction SilentlyContinue }
        (Get-Content (Join-Path $script:Infra 'sessionhost.bicepparam') -Raw) | Should -Match "readEnvironmentVariable\('AVD_REGISTRATION_TOKEN'\)"
    }
}
