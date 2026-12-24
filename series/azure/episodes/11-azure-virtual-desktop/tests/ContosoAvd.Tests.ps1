# Pester 5+ tests for the ContosoAvd module. No Azure: Invoke-AzCli and Invoke-AzRest are mocked inside the
# module, and the Azure answers come from tests/fixtures (zero GUIDs, fictional names).
# Run: pwsh -NoProfile -Command "Invoke-Pester ./tests -Output Detailed"

BeforeAll {
    $root = Split-Path $PSScriptRoot -Parent
    Import-Module (Join-Path $root 'src/ContosoAvd') -Force
    $fixtures = Join-Path $PSScriptRoot 'fixtures'
    $script:Fx = @{}
    foreach ($name in 'hostpool', 'appgroups', 'workspaces', 'sessionhosts', 'scalingplans', 'roleassignments') {
        $script:Fx[$name] = Get-Content -Raw (Join-Path $fixtures "$name.json")
    }
    # Each test gets fresh objects (tests change them)
    function New-State {
        param([hashtable] $Json)
        $roles = $Json.roleassignments | ConvertFrom-Json -Depth 30
        [pscustomobject]@{
            HostPool             = $Json.hostpool | ConvertFrom-Json -Depth 30
            AppGroups            = @(($Json.appgroups | ConvertFrom-Json -Depth 30).value)
            Workspaces           = @(($Json.workspaces | ConvertFrom-Json -Depth 30).value)
            SessionHosts         = @()
            SessionHostsArm      = @(($Json.sessionhosts | ConvertFrom-Json -Depth 30).value)
            AppGroupAssignments  = @($roles.appGroup)
            VmLoginAssignments   = @($roles.resourceGroup)
            ScalingPlans         = @(($Json.scalingplans | ConvertFrom-Json -Depth 30).value)
            AutoscaleAssignments = @($roles.autoscaleSubscription)
        }
    }
}

Describe 'Nothing identifying reaches the screen' {
    It 'masks GUIDs, sign-in names and directory names in error text' {
        InModuleScope ContosoAvd {
            $text = 'Scope /subscriptions/00000000-0000-0000-0000-000000000000 denied for alex.demo@contoso.example in contoso.onmicrosoft.com'
            $clean = Hide-AvdIdentifier $text
            $clean | Should -Not -Match '[0-9a-f]{8}-[0-9a-f]{4}'
            $clean | Should -Not -Match '@'
            $clean | Should -Not -Match 'onmicrosoft'
            $clean | Should -Match '<id>'
        }
    }

    It 'never copies the registration key out of the host pool' {
        InModuleScope ContosoAvd -Parameters @{ Json = $script:Fx.hostpool } {
            param($Json)
            $pool = ConvertTo-AvdHostPool -Arm ($Json | ConvertFrom-Json -Depth 30)
            ($pool | ConvertTo-Json -Depth 5) | Should -Not -Match 'fixture-registration-key'
            $pool.KeyExpires.Kind | Should -Be 'Utc'
            $pool.KeyExpires.Hour | Should -Be 12
            $pool.MaxSessions | Should -Be 4
        }
    }

    It 'keeps only the check name and result from session host health (failure details can name the directory)' {
        InModuleScope ContosoAvd -Parameters @{ Json = $script:Fx.sessionhosts } {
            param($Json)
            $sessionHost = ConvertTo-AvdSessionHost -Arm (($Json | ConvertFrom-Json -Depth 30).value[0])
            $sessionHost.Name | Should -Be 'avd-desk-0'
            $sessionHost.VmName | Should -Be 'avd-desk-0'
            $sessionHost.Status | Should -Be 'Available'
            @($sessionHost.Health).Count | Should -Be 2
            ($sessionHost | ConvertTo-Json -Depth 5) | Should -Not -Match 'fixture directory|subscriptions'
        }
    }

    It 'lets the Azure CLI fill in the subscription, so no subscription ID is ever typed' {
        InModuleScope ContosoAvd {
            Get-AvdArmUrl -ResourceGroup 'rg-x' -Path 'hostPools' | Should -BeLike '/subscriptions/{subscriptionId}/resourceGroups/rg-x/providers/Microsoft.DesktopVirtualization/hostPools?api-version=2024-04-03'
        }
    }

    It 'passes a request body to az rest as a temporary file and deletes it afterwards' {
        InModuleScope ContosoAvd {
            $script:seen = $null
            Mock Invoke-AzCli { $script:seen = $Arguments; $file = ($Arguments[[array]::IndexOf($Arguments, '--body') + 1]).TrimStart('@'); $script:content = Get-Content -Raw $file; $script:file = $file; [pscustomobject]@{ ok = 1 } }
            Invoke-AzRest -Method patch -Url '/x' -Body @{ properties = @{ allowNewSession = $false } } | Out-Null
            $script:content | Should -Match '"allowNewSession":false'
            Test-Path $script:file | Should -BeFalse
            $script:seen | Should -Contain 'Content-Type=application/json'
        }
    }
}

Describe 'Test-AvdChain decides every link from what Azure returned' {
    BeforeEach {
        $state = New-State -Json $script:Fx
        $state.SessionHosts = @(InModuleScope ContosoAvd -Parameters @{ Arm = $state.SessionHostsArm } { param($Arm) $Arm | ForEach-Object { ConvertTo-AvdSessionHost -Arm $_ } })
    }

    It 'passes all ten links for a complete deployment' {
        $links = @(InModuleScope ContosoAvd -Parameters @{ State = $state } { param($State) Get-AvdChainLink -State $State })
        $links.Count | Should -Be 10
        @($links | Where-Object Result -ne 'PASS').Link | Should -BeNullOrEmpty
        ($links | Where-Object Link -like 'Users are assigned*').Detail | Should -Be 'group sg-contoso-order-desk, 1 other principal'
        ($links | Where-Object Link -like 'A scaling plan*').Detail | Should -Be 'sp-contoso-orderdesk, autoscale off'
    }

    It 'never puts a sign-in name or an ID in a detail' {
        $links = @(InModuleScope ContosoAvd -Parameters @{ State = $state } { param($State) Get-AvdChainLink -State $State })
        foreach ($link in $links) {
            $link.Detail | Should -Not -Match '@|[0-9a-f]{8}-[0-9a-f]{4}|/subscriptions/'
        }
    }

    It 'fails "accepts new sessions" when drain mode is on, and names the host' {
        $state.SessionHosts[0].AllowNewSession = $false
        $links = @(InModuleScope ContosoAvd -Parameters @{ State = $state } { param($State) Get-AvdChainLink -State $State })
        $link = $links | Where-Object Link -eq 'A healthy host accepts new sessions'
        $link.Result | Should -Be 'FAIL'
        $link.Detail | Should -Be 'drain mode is on: avd-desk-0'
        ($links | Where-Object Link -eq 'A session host is registered and healthy').Result | Should -Be 'PASS'
    }

    It 'fails "free session slot" when every session up to the host pool limit is used' {
        $state.SessionHosts[0].Sessions = 4
        $link = InModuleScope ContosoAvd -Parameters @{ State = $state } { param($State) Get-AvdChainLink -State $State } | Where-Object Link -eq 'That host has a free session slot'
        $link.Result | Should -Be 'FAIL'
        $link.Detail | Should -Be 'all 4 sessions per host are in use'
    }

    It 'fails the autoscale link when the role is only on the resource group (Learn: autoscale will not work properly)' {
        $roles = $script:Fx.roleassignments | ConvertFrom-Json -Depth 30
        $state.AutoscaleAssignments = @($roles.autoscaleResourceGroup)
        $state.ScalingPlans[0].properties.hostPoolReferences[0].scalingPlanEnabled = $true
        $link = InModuleScope ContosoAvd -Parameters @{ State = $state } { param($State) Get-AvdChainLink -State $State } | Where-Object Link -like 'Autoscale may power hosts*'
        $link.Result | Should -Be 'FAIL'
        $link.Detail | Should -Match 'below the subscription'
    }

    It 'skips the autoscale link when autoscale is off and the role was never granted' {
        $state.AutoscaleAssignments = @()
        $links = @(InModuleScope ContosoAvd -Parameters @{ State = $state } { param($State) Get-AvdChainLink -State $State })
        $link = $links | Where-Object Link -like 'Autoscale may power hosts*'
        $link.Result | Should -Be 'SKIP'
        $link.Detail | Should -Be 'autoscale is off: the role is needed only when it is switched on'
        @($links | Where-Object Result -eq 'FAIL').Count | Should -Be 0
    }

    It 'skips the autoscale link when autoscale is off and the role is only on the resource group' {
        $roles = $script:Fx.roleassignments | ConvertFrom-Json -Depth 30
        $state.AutoscaleAssignments = @($roles.autoscaleResourceGroup)
        $link = InModuleScope ContosoAvd -Parameters @{ State = $state } { param($State) Get-AvdChainLink -State $State } | Where-Object Link -like 'Autoscale may power hosts*'
        $link.Result | Should -Be 'SKIP'
        $link.Detail | Should -Be 'autoscale off; role only on the resource group'
    }

    It 'fails the autoscale link when autoscale is on and the role is missing' {
        $state.AutoscaleAssignments = @()
        $state.ScalingPlans[0].properties.hostPoolReferences[0].scalingPlanEnabled = $true
        $link = InModuleScope ContosoAvd -Parameters @{ State = $state } { param($State) Get-AvdChainLink -State $State } | Where-Object Link -like 'Autoscale may power hosts*'
        $link.Result | Should -Be 'FAIL'
    }

    It 'fails when the session host is Unavailable' {
        $state.SessionHosts[0].Status = 'Unavailable'
        $link = InModuleScope ContosoAvd -Parameters @{ State = $state } { param($State) Get-AvdChainLink -State $State } | Where-Object Link -eq 'A session host is registered and healthy'
        $link.Result | Should -Be 'FAIL'
        $link.Detail | Should -Be '0 of 1 Available'
    }

    It 'fails when clients are not told the hosts are Microsoft Entra joined' {
        $state.HostPool.properties.customRdpProperty = 'audiomode:i:0;'
        $link = InModuleScope ContosoAvd -Parameters @{ State = $state } { param($State) Get-AvdChainLink -State $State } | Where-Object Link -eq 'Clients are told the hosts are Entra joined'
        $link.Result | Should -Be 'FAIL'
    }

    It 'fails when the workspace does not publish the application group' {
        $state.Workspaces[0].properties.applicationGroupReferences = @()
        $link = InModuleScope ContosoAvd -Parameters @{ State = $state } { param($State) Get-AvdChainLink -State $State } | Where-Object Link -eq 'Workspace publishes the application group'
        $link.Result | Should -Be 'FAIL'
        $link.Detail | Should -Be 'no workspace lists ag-contoso-orderdesk'
    }

    It 'fails when nobody may sign in to the Entra joined hosts' {
        $state.VmLoginAssignments = @()
        $link = InModuleScope ContosoAvd -Parameters @{ State = $state } { param($State) Get-AvdChainLink -State $State } | Where-Object Link -eq 'Users may sign in to the Entra joined hosts'
        $link.Result | Should -Be 'FAIL'
    }
}

Describe 'Scaling plan view' {
    It 'summarises the schedule and shows autoscale off' {
        InModuleScope ContosoAvd -Parameters @{ Json = $script:Fx.scalingplans } {
            param($Json)
            $plan = ConvertTo-AvdScalingPlan -Arm (($Json | ConvertFrom-Json -Depth 30).value[0])
            $plan.HostPool | Should -Be 'hp-contoso-orderdesk'
            $plan.Enabled | Should -BeFalse
            $plan.Schedule | Should -Be 'ramp-up 07:00, peak 09:00, ramp-down 18:00, off-peak 20:00'
            $plan.Days | Should -Be 'Mon Tue Wed Thu Fri'
            $plan.ExclusionTag | Should -Be 'excludeFromScaling'
        }
    }
}

Describe 'Drain mode' {
    BeforeEach {
        $script:hostJson = (($script:Fx.sessionhosts | ConvertFrom-Json -Depth 30).value[0] | ConvertTo-Json -Depth 30)
    }

    It 'sends allowNewSession = false and tags the VM so autoscale leaves it alone' {
        InModuleScope ContosoAvd -Parameters @{ HostJson = $script:hostJson } {
            param($HostJson)
            Mock Invoke-AzRest { $script:body = $Body; $arm = $HostJson | ConvertFrom-Json -Depth 30; $arm.properties.allowNewSession = $false; $arm }
            Mock Invoke-AzCli { if ($Arguments[0] -eq 'vm') { '/subscriptions/00000000-0000-0000-0000-000000000000/vm-id' } else { $script:tag = $Arguments; $null } }
            $result = Set-AvdDrainMode -ResourceGroup 'rg-contoso-azure-11' -HostPool 'hp-contoso-orderdesk' -SessionHost 'avd-desk-0' -On
            $script:body.properties.allowNewSession | Should -BeFalse
            $result.AllowNewSession | Should -BeFalse
            $script:tag | Should -Contain 'Merge'
            $script:tag | Should -Contain 'excludeFromScaling=maintenance'
        }
    }

    It 'removes the exclusion tag again with -Off' {
        InModuleScope ContosoAvd -Parameters @{ HostJson = $script:hostJson } {
            param($HostJson)
            Mock Invoke-AzRest { $script:body = $Body; $HostJson | ConvertFrom-Json -Depth 30 }
            Mock Invoke-AzCli { if ($Arguments[0] -eq 'vm') { 'vm-id' } else { $script:tag = $Arguments; $null } }
            Set-AvdDrainMode -ResourceGroup 'rg' -HostPool 'hp' -SessionHost 'avd-desk-0' -Off | Out-Null
            $script:body.properties.allowNewSession | Should -BeTrue
            $script:tag | Should -Contain 'Delete'
        }
    }

    It 'refuses to guess between on and off' {
        { Set-AvdDrainMode -ResourceGroup 'rg' -HostPool 'hp' -SessionHost 'x' } | Should -Throw 'Say -On or -Off.'
    }
}

Describe 'Preflight decisions' {
    It 'picks the newest Windows 11 Enterprise multi-session SKU and ignores other images' {
        InModuleScope ContosoAvd {
            Select-AvdImageSku -Sku 'win11-23h2-avd', 'win11-25h2-avd', 'win11-24h2-avd', 'win11-25h2-avd-m365', 'win11-25h2-ent' | Should -Be 'win11-25h2-avd'
            { Select-AvdImageSku -Sku 'win11-25h2-ent', 'win11-25h2-pro' } | Should -Throw '*no Windows 11 Enterprise multi-session SKU*'
        }
    }

    It 'accepts a size with generation 2, Trusted Launch and enough quota' {
        InModuleScope ContosoAvd {
            $sku = [pscustomobject]@{ name = 'Standard_D2s_v5'; family = 'standardDSv5Family'; restrictions = @()
                capabilities = @([pscustomobject]@{ name = 'vCPUs'; value = '2' }, [pscustomobject]@{ name = 'HyperVGenerations'; value = 'V1,V2' }) }
            $usage = @([pscustomobject]@{ name = [pscustomobject]@{ value = 'cores' }; limit = 10; currentValue = 0 },
                [pscustomobject]@{ name = [pscustomobject]@{ value = 'standardDSv5Family' }; limit = 10; currentValue = 2 })
            $result = Test-AvdVmSize -Size 'Standard_D2s_v5' -Sku @($sku) -Usage $usage
            $result.Ok | Should -BeTrue
            $result.Cores | Should -Be 2
        }
    }

    It 'stops before paying for a VM when the family quota is too small' {
        InModuleScope ContosoAvd {
            $sku = [pscustomobject]@{ name = 'Standard_D4s_v5'; family = 'standardDSv5Family'; restrictions = @()
                capabilities = @([pscustomobject]@{ name = 'vCPUs'; value = '4' }, [pscustomobject]@{ name = 'HyperVGenerations'; value = 'V1,V2' }) }
            $usage = @([pscustomobject]@{ name = [pscustomobject]@{ value = 'standardDSv5Family' }; limit = 4; currentValue = 2 })
            (Test-AvdVmSize -Size 'Standard_D4s_v5' -Sku @($sku) -Usage $usage).Reason | Should -Be 'quota standardDSv5Family: 2 cores free, 4 needed'
        }
    }

    It 'rejects sizes that are restricted, generation 1 only, or missing' {
        InModuleScope ContosoAvd {
            $gen1 = [pscustomobject]@{ name = 'Basic_A1'; family = 'basicA'; restrictions = @(); capabilities = @([pscustomobject]@{ name = 'HyperVGenerations'; value = 'V1' }) }
            (Test-AvdVmSize -Size 'Basic_A1' -Sku @($gen1)).Reason | Should -Match 'generation 2'
            $blocked = [pscustomobject]@{ name = 'Standard_X'; family = 'x'; capabilities = @(); restrictions = @([pscustomobject]@{ type = 'Location'; reasonCode = 'NotAvailableForSubscription' }) }
            (Test-AvdVmSize -Size 'Standard_X' -Sku @($blocked)).Reason | Should -Match 'NotAvailableForSubscription'
            (Test-AvdVmSize -Size 'Standard_Y' -Sku @()).Reason | Should -Match 'not offered'
        }
    }

    It 'generates a 24 character password with every character class, different each time' {
        InModuleScope ContosoAvd {
            $all = 1..20 | ForEach-Object { Get-AvdRandomPassword }
            ($all | Select-Object -Unique).Count | Should -Be 20
            foreach ($p in $all) {
                $p.Length | Should -Be 24
                $p | Should -MatchExactly '[A-Z]'
                $p | Should -MatchExactly '[a-z]'
                $p | Should -Match '[2-9]'
                $p | Should -Match '[-_]'
            }
        }
    }
}

Describe 'Autoscale role on the subscription' {
    BeforeAll {
        $script:roles = $script:Fx.roleassignments
    }

    It 'keeps an existing subscription assignment and creates nothing' {
        InModuleScope ContosoAvd -Parameters @{ Roles = $script:roles } {
            param($Roles)
            $r = $Roles | ConvertFrom-Json -Depth 30
            $script:created = $false
            Mock Get-AvdServicePrincipalId { '00000000-0000-0000-0000-000000000009' }
            Mock Get-AvdSubscriptionScope { '/subscriptions/00000000-0000-0000-0000-000000000000' }
            Mock Get-AvdAutoscaleAssignment { $r.autoscaleSubscription }
            Mock Invoke-AzCli { $script:created = $true }
            Grant-AvdAutoscaleRole | Should -Be 'already assigned'
            $script:created | Should -BeFalse
        }
    }

    It 'assigns the role at subscription scope, with the marker, when only a resource group assignment exists' {
        InModuleScope ContosoAvd -Parameters @{ Roles = $script:roles } {
            param($Roles)
            $r = $Roles | ConvertFrom-Json -Depth 30
            Mock Get-AvdServicePrincipalId { '00000000-0000-0000-0000-000000000009' }
            Mock Get-AvdSubscriptionScope { '/subscriptions/00000000-0000-0000-0000-000000000000' }
            Mock Get-AvdAutoscaleAssignment { $r.autoscaleResourceGroup }
            Mock Invoke-AzCli { $script:args = $Arguments }
            Grant-AvdAutoscaleRole | Should -Be 'assigned on the subscription'
            $script:args[0..2] -join ' ' | Should -Be 'role assignment create'
            $script:args[[array]::IndexOf($script:args, '--scope') + 1] | Should -Be '/subscriptions/00000000-0000-0000-0000-000000000000'
            $script:args[[array]::IndexOf($script:args, '--role') + 1] | Should -Be 'Desktop Virtualization Power On Off Contributor'
            $script:args | Should -Contain $script:RoleMarker
        }
    }

    It 'teardown removes only the assignment this demo created' {
        InModuleScope ContosoAvd -Parameters @{ Roles = $script:roles } {
            param($Roles)
            $r = $Roles | ConvertFrom-Json -Depth 30
            $script:deleted = @()
            Mock Get-AvdServicePrincipalId { 'sp' }
            Mock Get-AvdAutoscaleAssignment { @($r.autoscaleSubscription) + @($r.autoscaleResourceGroup) }
            Mock Invoke-AzCli { $script:deleted += $Arguments[[array]::IndexOf($Arguments, '--ids') + 1] }
            Revoke-AvdAutoscaleRole | Should -Be 1
            $script:deleted | Should -Be @($r.autoscaleSubscription[0].id)
        }
    }
}

Describe 'Teardown safety' {
    It 'refuses to delete a resource group that Deploy-Avd.ps1 did not tag' {
        InModuleScope ContosoAvd {
            $script:calls = @()
            Mock Write-AvdStep {}
            Mock Invoke-AzCli {
                $script:calls += ($Arguments[0..1] -join ' ')
                switch ($Arguments[0..1] -join ' ') {
                    'group exists' { 'true' }
                    'group show' { [pscustomobject]@{ tags = [pscustomobject]@{ workload = 'payroll' } } }
                }
            }
            { Remove-AvdDeployment -ResourceGroup 'rg-someone-else' } | Should -Throw '*did not create it*'
            $script:calls | Should -Not -Contain 'group delete'
        }
    }

    It 'finds the leftover Microsoft Entra device by the VM name and deletes it' {
        InModuleScope ContosoAvd {
            $script:deletes = @()
            Mock Invoke-AzRest {
                if ($Method -eq 'delete') { $script:deletes += $Url; return $null }
                [pscustomobject]@{ value = @([pscustomobject]@{ id = '00000000-0000-0000-0000-00000000000d'; displayName = 'avd-desk-0' }) }
            }
            Remove-AvdEntraDevice -DisplayName 'avd-desk-0' | Should -Be 1
            $script:deletes | Should -Be @('https://graph.microsoft.com/v1.0/devices/00000000-0000-0000-0000-00000000000d')
        }
    }
}
