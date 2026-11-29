#Requires -Version 7.2
# DEVLADLOG Azure #11 - Azure Virtual Desktop for the Contoso order desk.
# Everything talks to Azure through the signed-in Azure CLI. Nothing here prints a subscription ID,
# a tenant ID, a resource ID or a user name: the objects it returns carry names only.
Set-StrictMode -Version Latest

$script:ApiVersion = '2024-04-03'
$script:Provider = 'Microsoft.DesktopVirtualization'
$script:Graph = 'https://graph.microsoft.com/v1.0'
$script:Workload = 'contoso-order-desk'
$script:GroupMarker = 'DEVLADLOG Azure 11 demo group. Created by Deploy-Avd.ps1, removed by Remove-Avd.ps1.'
$script:InfraPath = Join-Path (Split-Path $PSScriptRoot -Parent) 'infra'
# Learn, "Assign RBAC roles to the Azure Virtual Desktop service principals": the application ID is the same in every
# tenant; the object ID is not, so it is looked up and never shown.
$script:AvdAppId = '9cdead84-a844-4324-93f2-b2e6bb768d07'
$script:PowerRole = 'Desktop Virtualization Power On Off Contributor'
$script:RoleMarker = 'DEVLADLOG Azure 11: lets autoscale start and stop session hosts. Removed by Remove-Avd.ps1.'
$script:ExclusionTag = 'excludeFromScaling'
$script:Clock = [Diagnostics.Stopwatch]::new()

#region Azure CLI plumbing ---------------------------------------------------------------------

function Hide-AvdIdentifier {
    # Error text from Azure often quotes IDs and account names. Nothing like that may reach the screen.
    param([AllowNull()] [AllowEmptyString()] [string] $Text)
    if ([string]::IsNullOrEmpty($Text)) { return '' }
    $clean = $Text -replace '[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}', '<id>'
    $clean = $clean -replace '[\w.+-]+@[\w-]+(\.[\w-]+)+', '<address>'
    $clean = $clean -replace '[\w-]+\.onmicrosoft\.com', '<directory>'
    $temp = [IO.Path]::GetTempPath().TrimEnd('\', '/')
    if ($temp.Length -gt 3) { $clean = $clean.Replace($temp, '<temp>') }
    if ($clean.Length -gt 1500) { $clean = $clean.Substring(0, 1500) + ' ...' }
    return $clean
}

function Invoke-AzCli {
    # Runs "az <arguments>" and returns the parsed JSON (or the text with -Text). Warnings on stderr are
    # ignored on success; on failure the error text is cleaned of identifiers before it is thrown.
    [CmdletBinding()]
    param([Parameter(Mandatory)] [string[]] $Arguments, [switch] $Text)
    $previous = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        $global:LASTEXITCODE = 0
        $all = @(& az @Arguments 2>&1)
        $code = $global:LASTEXITCODE
    }
    catch [System.Management.Automation.CommandNotFoundException] {
        throw 'The Azure CLI (az) is not on PATH.'
    }
    finally { $ErrorActionPreference = $previous }
    $stdout = @($all | Where-Object { $_ -isnot [System.Management.Automation.ErrorRecord] }) -join "`n"
    $stderr = @($all | Where-Object { $_ -is [System.Management.Automation.ErrorRecord] } | ForEach-Object { "$_" }) -join "`n"
    if ($code -ne 0) {
        throw "az $($Arguments[0]) failed (exit code $code): $(Hide-AvdIdentifier $stderr)"
    }
    if ($Text) { return $stdout.Trim() }
    if ([string]::IsNullOrWhiteSpace($stdout)) { return $null }
    return ($stdout | ConvertFrom-Json -Depth 30)
}

function Save-AvdTempFile {
    param([Parameter(Mandatory)] [string] $Content)
    $path = Join-Path ([IO.Path]::GetTempPath()) ("avd-" + [guid]::NewGuid().ToString('N') + '.json')
    [IO.File]::WriteAllText($path, $Content, [Text.UTF8Encoding]::new($false))
    return $path
}

function Invoke-AzRest {
    # "az rest" with the body and the query string passed as files, so no quoting can go wrong on
    # Windows (az is a .cmd there). In --url the token {subscriptionId} is filled in by the CLI itself.
    [CmdletBinding()]
    param(
        [ValidateSet('get', 'post', 'patch', 'put', 'delete')] [string] $Method = 'get',
        [Parameter(Mandatory)] [string] $Url,
        [object] $Body,
        [hashtable] $Query
    )
    $azArgs = @('rest', '--method', $Method, '--url', $Url, '--output', 'json')
    $files = @()
    try {
        if ($null -ne $Body) {
            $file = Save-AvdTempFile -Content ($Body | ConvertTo-Json -Depth 20 -Compress)
            $files += $file
            $azArgs += @('--body', "@$file", '--headers', 'Content-Type=application/json')
        }
        if ($Query) {
            $file = Save-AvdTempFile -Content ($Query | ConvertTo-Json -Compress)
            $files += $file
            $azArgs += @('--url-parameters', "@$file")
        }
        return (Invoke-AzCli -Arguments $azArgs)
    }
    finally { $files | Where-Object { $_ } | Remove-Item -Force -ErrorAction SilentlyContinue }
}

function Get-AvdArmUrl {
    param([Parameter(Mandatory)] [string] $ResourceGroup, [Parameter(Mandatory)] [string] $Path)
    return "/subscriptions/{subscriptionId}/resourceGroups/$ResourceGroup/providers/$script:Provider/$Path" + "?api-version=$script:ApiVersion"
}

function Get-AvdArmList {
    param([Parameter(Mandatory)] [string] $ResourceGroup, [Parameter(Mandatory)] [string] $Path)
    $response = Invoke-AzRest -Url (Get-AvdArmUrl -ResourceGroup $ResourceGroup -Path $Path)
    if ($null -eq $response -or -not $response.PSObject.Properties['value']) { return @() }
    return @($response.value)
}

function Get-AvdProperty {
    # ARM leaves out properties that have no value; under strict mode a plain dot would throw.
    param([object] $InputObject, [Parameter(Mandatory)] [string] $Name, [object] $Default = $null)
    if ($null -ne $InputObject -and $InputObject.PSObject.Properties[$Name] -and $null -ne $InputObject.$Name) { return $InputObject.$Name }
    return $Default
}

function ConvertTo-AvdUtc {
    param([object] $Value)
    if ($null -eq $Value -or "$Value" -eq '') { return $null }
    if ($Value -is [datetime]) { return $Value.ToUniversalTime() }
    return [datetime]::Parse("$Value", [cultureinfo]::InvariantCulture, [Globalization.DateTimeStyles]::AdjustToUniversal -bor [Globalization.DateTimeStyles]::AssumeUniversal)
}

#endregion

#region Reading the deployment -----------------------------------------------------------------

function Resolve-AvdHostPoolName {
    param([Parameter(Mandatory)] [string] $ResourceGroup, [string] $HostPool)
    if ($HostPool) { return $HostPool }
    $pools = @(Get-AvdArmList -ResourceGroup $ResourceGroup -Path 'hostPools')
    if ($pools.Count -eq 0) { throw "No host pool in resource group $ResourceGroup." }
    if ($pools.Count -gt 1) { throw "Resource group $ResourceGroup has $($pools.Count) host pools: say which one with -HostPool." }
    return $pools[0].name
}

function ConvertTo-AvdHostPool {
    param([Parameter(Mandatory)] [object] $Arm)
    $p = $Arm.properties
    # registrationInfo can carry the registration key: only its expiry time is ever copied out
    $registration = Get-AvdProperty $p 'registrationInfo'
    return [pscustomobject]@{
        PSTypeName       = 'ContosoAvd.HostPool'
        Name             = $Arm.name
        Type             = Get-AvdProperty $p 'hostPoolType'
        Balancer         = Get-AvdProperty $p 'loadBalancerType'
        MaxSessions      = Get-AvdProperty $p 'maxSessionLimit'
        AppGroupType     = Get-AvdProperty $p 'preferredAppGroupType'
        StartVMOnConnect = [bool](Get-AvdProperty $p 'startVMOnConnect' $false)
        RdpProperties    = Get-AvdProperty $p 'customRdpProperty' ''
        KeyExpires       = ConvertTo-AvdUtc (Get-AvdProperty $registration 'expirationTime')
    }
}

function ConvertTo-AvdSessionHost {
    param([Parameter(Mandatory)] [object] $Arm)
    $p = $Arm.properties
    $health = @(Get-AvdProperty $p 'sessionHostHealthCheckResults' @() | ForEach-Object {
            # the failure details can name the directory, so only the check and its result are kept
            [pscustomobject]@{ Check = $_.healthCheckName; Result = $_.healthCheckResult }
        })
    return [pscustomobject]@{
        PSTypeName      = 'ContosoAvd.SessionHost'
        Name            = ($Arm.name -split '/')[-1]
        Status          = Get-AvdProperty $p 'status'
        AllowNewSession = [bool](Get-AvdProperty $p 'allowNewSession' $false)
        Sessions        = [int](Get-AvdProperty $p 'sessions' 0)
        AgentVersion    = Get-AvdProperty $p 'agentVersion'
        OsVersion       = Get-AvdProperty $p 'osVersion'
        UpdateState     = Get-AvdProperty $p 'updateState'
        LastHeartbeat   = ConvertTo-AvdUtc (Get-AvdProperty $p 'lastHeartBeat')
        VmName          = ("$(Get-AvdProperty $p 'resourceId' '')" -split '/')[-1]
        Health          = $health
    }
}

function Get-AvdHostPool {
    <#
    .SYNOPSIS
    The host pool settings that matter: type, load balancing, session limit, when the registration key expires.
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory, Position = 0)] [string] $ResourceGroup, [string] $HostPool)
    $name = Resolve-AvdHostPoolName -ResourceGroup $ResourceGroup -HostPool $HostPool
    $arm = Invoke-AzRest -Url (Get-AvdArmUrl -ResourceGroup $ResourceGroup -Path "hostPools/$name")
    $pool = ConvertTo-AvdHostPool -Arm $arm
    if (-not $pool.KeyExpires) {
        # A GET of the host pool leaves registrationInfo empty: ask for the current key and keep only its expiry time.
        $key = Invoke-AzRest -Method post -Url (Get-AvdArmUrl -ResourceGroup $ResourceGroup -Path "hostPools/$name/retrieveRegistrationToken")
        $pool.KeyExpires = ConvertTo-AvdUtc (Get-AvdProperty $key 'expirationTime')
        $key = $null
    }
    $pool
}

function Get-AvdSessionHost {
    <#
    .SYNOPSIS
    The session hosts of a host pool: status, drain mode (AllowNewSession), sessions, agent, last heartbeat.
    .DESCRIPTION
    The Azure CLI extension for Azure Virtual Desktop has no session host command, so this reads the
    Azure Resource Manager REST API with "az rest".
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory, Position = 0)] [string] $ResourceGroup, [string] $HostPool)
    $pool = Resolve-AvdHostPoolName -ResourceGroup $ResourceGroup -HostPool $HostPool
    $url = Get-AvdArmUrl -ResourceGroup $ResourceGroup -Path "hostPools/$pool/sessionHosts"
    $response = Invoke-AzRest -Method get -Url $url
    @(Get-AvdProperty $response 'value' @()) | ForEach-Object { ConvertTo-AvdSessionHost -Arm $_ }
}

function Get-AvdSessionHostHealth {
    <#
    .SYNOPSIS
    The health checks the agent reports for every session host, one row per check.
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory, Position = 0)] [string] $ResourceGroup, [string] $HostPool)
    foreach ($sessionHost in @(Get-AvdSessionHost -ResourceGroup $ResourceGroup -HostPool $HostPool)) {
        foreach ($check in $sessionHost.Health) {
            [pscustomobject]@{ PSTypeName = 'ContosoAvd.HealthCheck'; SessionHost = $sessionHost.Name; Check = $check.Check; Result = $check.Result }
        }
    }
}

function ConvertTo-AvdScalingPlan {
    param([Parameter(Mandatory)] [object] $Arm, [string] $HostPoolId)
    $p = $Arm.properties
    $refs = @(Get-AvdProperty $p 'hostPoolReferences' @())
    $ref = @($refs | Where-Object { -not $HostPoolId -or $_.hostPoolArmPath -ieq $HostPoolId }) | Select-Object -First 1
    $time = { param($t) if ($t) { '{0:00}:{1:00}' -f [int]$t.hour, [int]$t.minute } }
    $schedule = @(Get-AvdProperty $p 'schedules' @()) | Select-Object -First 1
    return [pscustomobject]@{
        PSTypeName   = 'ContosoAvd.ScalingPlan'
        Name         = $Arm.name
        HostPool     = $(if ($ref) { ($ref.hostPoolArmPath -split '/')[-1] } else { '' })
        Enabled      = [bool]($ref -and (Get-AvdProperty $ref 'scalingPlanEnabled' $false))
        TimeZone     = Get-AvdProperty $p 'timeZone'
        ExclusionTag = Get-AvdProperty $p 'exclusionTag' ''
        Schedule     = $(if ($schedule) {
                'ramp-up {0}, peak {1}, ramp-down {2}, off-peak {3}' -f (& $time $schedule.rampUpStartTime), (& $time $schedule.peakStartTime),
                (& $time $schedule.rampDownStartTime), (& $time $schedule.offPeakStartTime) } else { 'no schedule' })
        Days         = $(if ($schedule) { @($schedule.daysOfWeek | ForEach-Object { "$_".Substring(0, 3) }) -join ' ' } else { '' })
    }
}

function Get-AvdScalingPlan {
    <#
    .SYNOPSIS
    The scaling plans in a resource group: which host pool, autoscale on or off, time zone, exclusion tag, schedule.
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory, Position = 0)] [string] $ResourceGroup)
    Get-AvdArmList -ResourceGroup $ResourceGroup -Path 'scalingPlans' | ForEach-Object { ConvertTo-AvdScalingPlan -Arm $_ }
}

function Set-AvdDrainMode {
    <#
    .SYNOPSIS
    Turns drain mode on or off for a session host. Drain mode on means allowNewSession = false.
    .DESCRIPTION
    Learn: a drained host takes no new sessions; sessions that already exist stay until the user signs
    out, and a user with a session on that host is still sent back to it.
    Autoscale can change drain mode, so -On also tags the VM with the scaling plan's exclusion tag
    (excludeFromScaling) and -Off removes it again.
    #>
    [CmdletBinding(SupportsShouldProcess)]
    param(
        [Parameter(Mandatory, Position = 0)] [string] $ResourceGroup,
        [string] $HostPool,
        [string] $SessionHost,
        [switch] $On,
        [switch] $Off
    )
    if ($On -eq $Off) { throw 'Say -On or -Off.' }
    $pool = Resolve-AvdHostPoolName -ResourceGroup $ResourceGroup -HostPool $HostPool
    if (-not $SessionHost) {
        $hosts = @(Get-AvdSessionHost -ResourceGroup $ResourceGroup -HostPool $pool)
        if ($hosts.Count -ne 1) { throw "Host pool $pool has $($hosts.Count) session hosts: say which one with -SessionHost." }
        $SessionHost = $hosts[0].Name
    }
    $url = Get-AvdArmUrl -ResourceGroup $ResourceGroup -Path "hostPools/$pool/sessionHosts/$([uri]::EscapeDataString($SessionHost))"
    $body = @{ properties = @{ allowNewSession = (-not $On) } }
    if ($PSCmdlet.ShouldProcess($SessionHost, "drain mode $(if ($On) { 'on' } else { 'off' })")) {
        $updated = Invoke-AzRest -Method patch -Url $url -Body $body
        $result = ConvertTo-AvdSessionHost -Arm $updated   # not $sessionHost: that is the [string] parameter -SessionHost
        if ($result.VmName) {
            $vmId = Invoke-AzCli -Arguments @('vm', 'show', '--resource-group', $ResourceGroup, '--name', $result.VmName, '--query', 'id', '--output', 'tsv') -Text
            $operation = if ($On) { 'Merge' } else { 'Delete' }
            Invoke-AzCli -Arguments @('tag', 'update', '--resource-id', $vmId, '--operation', $operation, '--tags', "$script:ExclusionTag=maintenance", '--output', 'none') | Out-Null
        }
        $result
    }
}

#endregion

#region The chain: everything that must hold before a user gets a desktop ----------------------

function Get-AvdGroupName {
    # Names of the groups in a list of role assignments, and a count of everything else: user names
    # are sign-in names, so they are counted, never shown.
    param([object[]] $Assignment)
    $items = @($Assignment | Where-Object { $_ })
    $groups = @($items | Where-Object { (Get-AvdProperty $_ 'principalType') -eq 'Group' })
    $parts = @($groups | ForEach-Object { "group $(Get-AvdProperty $_ 'principalName' '(name not readable)')" } | Select-Object -Unique)
    $others = $items.Count - $groups.Count
    if ($others -gt 0) { $parts += "$others other principal$(if ($others -ne 1) { 's' })" }
    return ($parts -join ', ')
}

function Get-AvdChainLink {
    # Pure: takes what Azure returned (see Get-AvdState) and decides every link. Tested without Azure.
    param([Parameter(Mandatory)] [object] $State)
    $pool = $State.HostPool
    $poolProperties = $pool.properties
    $link = {
        param([string] $Name, [bool] $Ok, [string] $Detail)
        [pscustomobject]@{ PSTypeName = 'ContosoAvd.ChainLink'; Link = $Name; Result = $(if ($Ok) { 'PASS' } else { 'FAIL' }); Detail = $Detail }
    }

    $desktopGroup = @($State.AppGroups | Where-Object {
            $_.properties.applicationGroupType -eq 'Desktop' -and $_.properties.hostPoolArmPath -ieq $pool.id }) | Select-Object -First 1
    $workspace = $null
    if ($desktopGroup) {
        $workspace = @($State.Workspaces | Where-Object {
                @(Get-AvdProperty $_.properties 'applicationGroupReferences' @()) -icontains $desktopGroup.id }) | Select-Object -First 1
    }
    & $link 'Workspace publishes the application group' ([bool]$workspace) $(
        if ($workspace) { "$($workspace.name) -> $($desktopGroup.name)" } elseif ($desktopGroup) { "no workspace lists $($desktopGroup.name)" } else { 'no application group to publish' })
    & $link 'Application group points at the host pool' ([bool]$desktopGroup) $(
        if ($desktopGroup) { "$($desktopGroup.name) -> $($pool.name)" } else { "no desktop application group for $($pool.name)" })

    $desktopUsers = @($State.AppGroupAssignments | Where-Object { $_.roleDefinitionName -eq 'Desktop Virtualization User' })
    & $link 'Users are assigned to the application group' ($desktopUsers.Count -gt 0) $(
        if ($desktopUsers.Count) { Get-AvdGroupName $desktopUsers } else { 'nobody has Desktop Virtualization User' })

    $vmLogins = @($State.VmLoginAssignments | Where-Object { $_.roleDefinitionName -in 'Virtual Machine User Login', 'Virtual Machine Administrator Login' })
    & $link 'Users may sign in to the Entra joined hosts' ($vmLogins.Count -gt 0) $(
        if ($vmLogins.Count) { Get-AvdGroupName $vmLogins } else { 'nobody has Virtual Machine User Login' })

    $rdp = "$(Get-AvdProperty $poolProperties 'customRdpProperty' '')"
    $entraProperty = @('targetisaadjoined:i:1', 'enablerdsaadauth:i:1') | Where-Object { $rdp -like "*$_*" } | Select-Object -First 1
    & $link 'Clients are told the hosts are Entra joined' ([bool]$entraProperty) $(
        if ($entraProperty) { $entraProperty } else { 'no targetisaadjoined or enablerdsaadauth property' })

    $plan = @($State.ScalingPlans | Where-Object {
            @(Get-AvdProperty $_.properties 'hostPoolReferences' @() | Where-Object { $_.hostPoolArmPath -ieq $pool.id }).Count -gt 0 }) | Select-Object -First 1
    & $link 'A scaling plan is attached to the host pool' ([bool]$plan) $(
        if ($plan) { $view = ConvertTo-AvdScalingPlan -Arm $plan -HostPoolId $pool.id; "$($view.Name), autoscale $(if ($view.Enabled) { 'on' } else { 'off' })" }
        else { 'no scaling plan references this host pool' })

    # Learn: below subscription scope (resource group, host pool, VM) the role "prevents autoscale from working properly".
    $power = @($State.AutoscaleAssignments | Where-Object { $_.roleDefinitionName -eq $script:PowerRole })
    $atSubscription = @($power | Where-Object { "$($_.scope)" -match '^/subscriptions/[^/]+/?$' })
    $autoscaleOn = $plan -and (ConvertTo-AvdScalingPlan -Arm $plan -HostPoolId $pool.id).Enabled
    $powerLink = & $link 'Autoscale may power hosts (role on the subscription)' ($atSubscription.Count -gt 0) $(
        if ($atSubscription.Count) { "$script:PowerRole, subscription scope" }
        elseif ($power.Count -and $autoscaleOn) { 'assigned below the subscription: Learn says autoscale will not work properly' }
        elseif ($power.Count) { 'autoscale off; role only on the resource group' }
        elseif ($plan -and -not $autoscaleOn) { 'autoscale is off: the role is needed only when it is switched on' }
        else { "the Azure Virtual Desktop service principal has no $script:PowerRole role" })
    # Nothing to power while autoscale is off: not a broken link, but not a pass either.
    if ($powerLink.Result -eq 'FAIL' -and $plan -and -not $autoscaleOn) { $powerLink.Result = 'SKIP' }
    $powerLink

    $hosts = @($State.SessionHosts)
    $healthy = @($hosts | Where-Object { $_.Status -eq 'Available' })
    & $link 'A session host is registered and healthy' ($healthy.Count -gt 0) $(
        if ($hosts.Count -eq 0) { 'no session host is registered' } else { "$($healthy.Count) of $($hosts.Count) Available" })

    $accepting = @($healthy | Where-Object { $_.AllowNewSession })
    $drained = @($healthy | Where-Object { -not $_.AllowNewSession })
    & $link 'A healthy host accepts new sessions' ($accepting.Count -gt 0) $(
        if ($accepting.Count) { "$($accepting.Count) accepting" }
        elseif ($drained.Count) { "drain mode is on: $($drained.Name -join ', ')" }
        else { 'no healthy host' })

    $limit = [int](Get-AvdProperty $poolProperties 'maxSessionLimit' 999999)
    $free = @($accepting | Where-Object { $_.Sessions -lt $limit })
    & $link 'That host has a free session slot' ($free.Count -gt 0) $(
        if ($free.Count) { "$(($free | Measure-Object Sessions -Sum).Sum) of $($free.Count * $limit) used" }
        elseif ($accepting.Count) { "all $limit sessions per host are in use" }
        else { 'no host to take the session' })
}

function Get-AvdRoleAssignment {
    param([Parameter(Mandatory)] [string] $Scope)
    @(Invoke-AzCli -Arguments @('role', 'assignment', 'list', '--scope', $Scope, '--include-inherited', '--output', 'json')) | Where-Object { $_ }
}

function Get-AvdServicePrincipalId {
    # Object ID of the Azure Virtual Desktop service principal in this tenant (kept in memory, never shown).
    Invoke-AzCli -Arguments @('ad', 'sp', 'show', '--id', $script:AvdAppId, '--query', 'id', '--output', 'tsv') -Text
}

function Get-AvdSubscriptionScope {
    "/subscriptions/$(Invoke-AzCli -Arguments @('account', 'show', '--query', 'id', '--output', 'tsv') -Text)"
}

function Get-AvdAutoscaleAssignment {
    # Every role assignment of the service principal in this subscription, at any scope, so a wrong scope shows too.
    param([Parameter(Mandatory)] [string] $PrincipalId)
    @(Invoke-AzCli -Arguments @('role', 'assignment', 'list', '--assignee', $PrincipalId, '--all', '--output', 'json')) | Where-Object { $_ }
}

function Get-AvdState {
    # Everything Test-AvdChain needs, read once. The resource IDs stay inside this object.
    param([Parameter(Mandatory)] [string] $ResourceGroup, [string] $HostPool)
    $name = Resolve-AvdHostPoolName -ResourceGroup $ResourceGroup -HostPool $HostPool
    $pool = Invoke-AzRest -Url (Get-AvdArmUrl -ResourceGroup $ResourceGroup -Path "hostPools/$name")
    $appGroups = @(Get-AvdArmList -ResourceGroup $ResourceGroup -Path 'applicationGroups')
    $desktopGroup = @($appGroups | Where-Object { $_.properties.hostPoolArmPath -ieq $pool.id }) | Select-Object -First 1
    $resourceGroupId = $pool.id -replace '(?i)/providers/Microsoft\.DesktopVirtualization/.*$', ''
    return [pscustomobject]@{
        HostPool            = $pool
        AppGroups           = $appGroups
        Workspaces          = @(Get-AvdArmList -ResourceGroup $ResourceGroup -Path 'workspaces')
        SessionHosts        = @(Get-AvdArmList -ResourceGroup $ResourceGroup -Path "hostPools/$name/sessionHosts" | ForEach-Object { ConvertTo-AvdSessionHost -Arm $_ })
        AppGroupAssignments = @(if ($desktopGroup) { Get-AvdRoleAssignment -Scope $desktopGroup.id })
        VmLoginAssignments  = @(Get-AvdRoleAssignment -Scope $resourceGroupId)
        ScalingPlans        = @(Get-AvdArmList -ResourceGroup $ResourceGroup -Path 'scalingPlans')
        AutoscaleAssignments = @(Get-AvdAutoscaleAssignment -PrincipalId (Get-AvdServicePrincipalId))
    }
}

function Test-AvdChain {
    <#
    .SYNOPSIS
    Checks every link between a user and a desktop: workspace, application group, assignments, host pool
    settings, session host health, drain mode and free sessions. One row per link, PASS or FAIL.
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory, Position = 0)] [string] $ResourceGroup, [string] $HostPool)
    Get-AvdChainLink -State (Get-AvdState -ResourceGroup $ResourceGroup -HostPool $HostPool)
}

#endregion

#region Microsoft Entra ID: the group, and the device objects a resource group delete leaves behind

function Get-AvdEntraDevice {
    # Device objects in Microsoft Entra ID with this display name (a session host's computer name).
    param([Parameter(Mandatory)] [string] $DisplayName)
    $response = Invoke-AzRest -Url "$script:Graph/devices" -Query @{ '$filter' = "displayName eq '$DisplayName'"; '$select' = 'id,displayName' }
    @(Get-AvdProperty $response 'value' @())
}

function Remove-AvdEntraDevice {
    # Learn: a device object with the same name makes the next Microsoft Entra join fail.
    # Deleting the VM or the resource group does not delete it. Returns how many were removed.
    [CmdletBinding(SupportsShouldProcess)]
    param([Parameter(Mandatory)] [string] $DisplayName)
    $removed = 0
    foreach ($device in @(Get-AvdEntraDevice -DisplayName $DisplayName)) {
        if ($PSCmdlet.ShouldProcess($DisplayName, 'delete the Microsoft Entra device object')) {
            Invoke-AzRest -Method delete -Url "$script:Graph/devices/$($device.id)" | Out-Null
            $removed++
        }
    }
    return $removed
}

function Get-AvdUserGroup {
    param([Parameter(Mandatory)] [string] $Name)
    $response = Invoke-AzRest -Url "$script:Graph/groups" -Query @{ '$filter' = "displayName eq '$Name'"; '$select' = 'id,displayName,description' }
    @(Get-AvdProperty $response 'value' @()) | Select-Object -First 1
}

function Initialize-AvdUserGroup {
    # Returns the security group whose members get the desktop; creates it when it is missing.
    param([Parameter(Mandatory)] [string] $Name)
    $group = Get-AvdUserGroup -Name $Name
    if ($group) { return $group }
    return (Invoke-AzRest -Method post -Url "$script:Graph/groups" -Body @{
            displayName = $Name; description = $script:GroupMarker; mailEnabled = $false; mailNickname = $Name; securityEnabled = $true })
}

function Get-AvdUser {
    # One user, found by the part of the sign-in name before the @. Returns id (kept in memory) and display name.
    param([Parameter(Mandatory)] [string] $UserNamePrefix)
    $users = Invoke-AzRest -Url "$script:Graph/users" -Query @{ '$filter' = "startswith(userPrincipalName,'$UserNamePrefix@')"; '$select' = 'id,displayName' }
    $found = @(Get-AvdProperty $users 'value' @())
    if ($found.Count -ne 1) { throw "Expected one user whose sign-in name starts with $UserNamePrefix@, found $($found.Count)." }
    return $found[0]
}

function Add-AvdGroupMember {
    <#
    .SYNOPSIS
    Adds a user to the desktop users group. The user is found by the part of the sign-in name before the @,
    so no directory name has to be typed; only the display name is returned.
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)] [string] $UserNamePrefix, [string] $Group = 'sg-contoso-order-desk')
    $target = Get-AvdUserGroup -Name $Group
    if (-not $target) { throw "Group $Group does not exist: run Deploy-Avd.ps1 first." }
    $user = Get-AvdUser -UserNamePrefix $UserNamePrefix
    try {
        Invoke-AzRest -Method post -Url "$script:Graph/groups/$($target.id)/members/`$ref" -Body @{ '@odata.id' = "$script:Graph/directoryObjects/$($user.id)" } | Out-Null
    }
    catch {
        if ("$_" -notmatch 'already exist') { throw }
    }
    return [pscustomobject]@{ Group = $Group; Member = $user.displayName }
}

#endregion

#region Deploy and tear down --------------------------------------------------------------------

function Grant-AvdAutoscaleRole {
    # Learn: Desktop Virtualization Power On Off Contributor for the Azure Virtual Desktop service principal, on the
    # subscription. An existing assignment is kept as it is; a new one carries a marker so that teardown removes only it.
    $principal = Get-AvdServicePrincipalId
    $scope = Get-AvdSubscriptionScope
    $existing = @(Get-AvdAutoscaleAssignment -PrincipalId $principal | Where-Object {
            $_.roleDefinitionName -eq $script:PowerRole -and "$($_.scope)".TrimEnd('/') -ieq $scope })
    if ($existing.Count) { return 'already assigned' }
    Invoke-AzCli -Arguments @('role', 'assignment', 'create', '--assignee-object-id', $principal, '--assignee-principal-type', 'ServicePrincipal',
        '--role', $script:PowerRole, '--scope', $scope, '--description', $script:RoleMarker, '--output', 'none') | Out-Null
    return 'assigned on the subscription'
}

function Revoke-AvdAutoscaleRole {
    # Removes only the assignment Grant-AvdAutoscaleRole created (same description). Returns how many were removed.
    [CmdletBinding(SupportsShouldProcess)]
    param()
    $removed = 0
    $mine = @(Get-AvdAutoscaleAssignment -PrincipalId (Get-AvdServicePrincipalId) | Where-Object {
            (Get-AvdProperty $_ 'description') -eq $script:RoleMarker })
    foreach ($assignment in $mine) {
        if ($PSCmdlet.ShouldProcess($script:PowerRole, 'remove the role assignment of the Azure Virtual Desktop service principal')) {
            Invoke-AzCli -Arguments @('role', 'assignment', 'delete', '--ids', $assignment.id, '--output', 'none') | Out-Null
            $removed++
        }
    }
    return $removed
}

function Write-AvdStep {
    [Diagnostics.CodeAnalysis.SuppressMessageAttribute('PSAvoidUsingWriteHost', '', Justification = 'Progress of an interactive deployment; nothing to pipe.')]
    param([Parameter(Mandatory)] [string] $Step, [Parameter(Mandatory)] [string] $Message)
    Write-Host ('[{0:mm\:ss}] {1,-15}{2}' -f $script:Clock.Elapsed, $Step, $Message)
}

function Select-AvdImageSku {
    # The newest Windows 11 Enterprise multi-session SKU in a list such as win11-23h2-avd, win11-24h2-avd.
    param([string[]] $Sku)
    $candidates = foreach ($name in @($Sku)) {
        if ($name -match '^win11-(\d{2})h(\d)-avd$') { [pscustomobject]@{ Name = $name; Order = [int]$Matches[1] * 10 + [int]$Matches[2] } }
    }
    $newest = $candidates | Sort-Object Order -Descending | Select-Object -First 1
    if (-not $newest) { throw 'The region lists no Windows 11 Enterprise multi-session SKU (win11-NNhN-avd) for the windows-11 offer.' }
    return $newest.Name
}

function Test-AvdVmSize {
    # Decides from "az vm list-skus" and "az vm list-usage" whether a size can be deployed here.
    param([Parameter(Mandatory)] [string] $Size, [object[]] $Sku, [object[]] $Usage)
    $result = [pscustomobject]@{ Ok = $false; Reason = ''; Cores = 0; Family = '' }
    $entry = @($Sku | Where-Object { $_ -and $_.name -eq $Size }) | Select-Object -First 1
    if (-not $entry) { $result.Reason = "$Size is not offered in this region"; return $result }
    $capability = @{}
    foreach ($item in @(Get-AvdProperty $entry 'capabilities' @())) { $capability[$item.name] = $item.value }
    $result.Cores = [int]$capability['vCPUs']
    $result.Family = "$(Get-AvdProperty $entry 'family' '')"
    $blocked = @(Get-AvdProperty $entry 'restrictions' @() | Where-Object { $_.type -eq 'Location' })
    if ($blocked.Count) { $result.Reason = "$Size is restricted for this subscription in this region ($($blocked[0].reasonCode))"; return $result }
    if ("$($capability['HyperVGenerations'])" -notmatch 'V2') { $result.Reason = "$Size cannot run generation 2 images (Windows 11 needs one)"; return $result }
    if ("$($capability['TrustedLaunchDisabled'])" -eq 'True') { $result.Reason = "$Size does not support Trusted Launch"; return $result }
    foreach ($quota in @($Usage | Where-Object { $_ -and $_.name.value -in 'cores', $result.Family })) {
        $freeCores = [int]$quota.limit - [int]$quota.currentValue
        if ($freeCores -lt $result.Cores) { $result.Reason = "quota $($quota.name.value): $freeCores cores free, $($result.Cores) needed"; return $result }
    }
    $result.Ok = $true
    return $result
}

function Get-AvdRandomPassword {
    # 24 characters that are safe on any command line; nobody needs to know it (reset it with az vm user update).
    $sets = 'ABCDEFGHJKLMNPQRSTUVWXYZ', 'abcdefghijkmnopqrstuvwxyz', '23456789', '-_'
    $pick = { param($chars) $chars[[Security.Cryptography.RandomNumberGenerator]::GetInt32($chars.Length)] }
    $characters = @($sets | ForEach-Object { & $pick $_ })
    $all = -join $sets
    while ($characters.Count -lt 24) { $characters += & $pick $all }
    return -join ($characters | Sort-Object { [Security.Cryptography.RandomNumberGenerator]::GetInt32(1000000) })
}

function Wait-AvdSessionHost {
    # Polls until the named session host is Available (and, after a restart, has sent a newer heartbeat).
    param(
        [Parameter(Mandatory)] [string] $ResourceGroup, [Parameter(Mandatory)] [string] $HostPool, [Parameter(Mandatory)] [string] $Name,
        [datetime] $HeartbeatAfter = [datetime]::MinValue, [int] $TimeoutMinutes = 25, [int] $PollSeconds = 20
    )
    $deadline = (Get-Date).AddMinutes($TimeoutMinutes)
    $last = ''
    do {
        $sessionHost = @(Get-AvdSessionHost -ResourceGroup $ResourceGroup -HostPool $HostPool) | Where-Object { $_.Name -like "$Name*" } | Select-Object -First 1
        $status = if ($sessionHost) { "$($sessionHost.Status)" } else { 'not registered yet' }
        $fresh = $sessionHost -and $sessionHost.LastHeartbeat -and $sessionHost.LastHeartbeat -gt $HeartbeatAfter
        if ($status -eq 'Available' -and -not $fresh) { $status = 'waiting for a heartbeat after the restart' }
        if ($status -ne $last) { Write-AvdStep 'waiting' "$Name $status"; $last = $status }
        if ($status -eq 'Available') { return $sessionHost }
        Start-Sleep -Seconds $PollSeconds
    } while ((Get-Date) -lt $deadline)
    throw "Session host $Name is '$last' after $TimeoutMinutes minutes. On the VM, check the Application event log (event 3277) and the RDAgentBootLoader service."
}

function Get-AvdRunCommandOutput {
    # What Install-AvdAgent.ps1 printed inside the VM, for when the session host deployment fails.
    param([Parameter(Mandatory)] [string] $ResourceGroup, [Parameter(Mandatory)] [string] $VmName)
    try {
        $run = Invoke-AzCli -Arguments @('vm', 'run-command', 'show', '--resource-group', $ResourceGroup, '--vm-name', $VmName,
            '--name', 'register-session-host', '--expand', 'instanceView', '--output', 'json')
        $view = Get-AvdProperty $run 'instanceView'
        $text = (@(Get-AvdProperty $view 'output' ''), @(Get-AvdProperty $view 'error' '')) -join ' '
        return (Hide-AvdIdentifier (($text -replace '\s+', ' ').Trim()))
    }
    catch { return '' }
}

function Invoke-AvdDeployment {
    <#
    .SYNOPSIS
    Deploys Azure Virtual Desktop for the Contoso order desk: the control plane objects, then one session
    host, registered with a short-lived key. Prints progress; shows no subscription, tenant or resource ID.
    #>
    [CmdletBinding()]
    param(
        [Parameter(Mandatory, Position = 0)] [string] $ResourceGroup,
        [string] $Location = 'westeurope',
        [ValidateLength(3, 15)] [string] $VmName = 'avd-desk-0',
        [string] $VmSize = 'Standard_D2s_v5',
        [string] $ImageSku,
        [ValidateSet('Windows_Client', 'None')] [string] $LicenseType = 'Windows_Client',
        [ValidateRange(1, 50)] [int] $MaxSessionLimit = 4,
        [string] $UsersGroupName = 'sg-contoso-order-desk',
        [string] $UserNamePrefix,
        [switch] $EnableAutoscale,
        [switch] $PreflightOnly,
        [switch] $SkipRestart
    )
    $script:Clock.Restart()

    # 1. Preflight: everything that can fail in a minute should fail before a VM is paid for.
    Invoke-AzCli -Arguments @('account', 'show', '--output', 'json') | Out-Null
    $provider = Invoke-AzCli -Arguments @('provider', 'show', '--namespace', $script:Provider, '--output', 'json')
    if ((Get-AvdProperty $provider 'registrationState') -ne 'Registered') {
        Write-AvdStep 'preflight' "registering the $script:Provider resource provider"
        Invoke-AzCli -Arguments @('provider', 'register', '--namespace', $script:Provider, '--wait', '--output', 'none') | Out-Null
    }
    $skus = @(Invoke-AzCli -Arguments @('vm', 'list-skus', '--location', $Location, '--size', $VmSize, '--resource-type', 'virtualMachines', '--all', '--output', 'json'))
    $usage = @(Invoke-AzCli -Arguments @('vm', 'list-usage', '--location', $Location, '--output', 'json'))
    $size = Test-AvdVmSize -Size $VmSize -Sku $skus -Usage $usage
    if (-not $size.Ok) { throw "Preflight: $($size.Reason). Choose another -VmSize or -Location." }
    if (-not $ImageSku) {
        $offered = @(Invoke-AzCli -Arguments @('vm', 'image', 'list-skus', '--location', $Location, '--publisher', 'MicrosoftWindowsDesktop', '--offer', 'windows-11', '--output', 'json'))
        $ImageSku = Select-AvdImageSku -Sku @($offered | ForEach-Object { $_.name })
    }
    $groupExists = (Invoke-AzCli -Arguments @('group', 'exists', '--name', $ResourceGroup) -Text) -eq 'true'
    $vmExists = $false
    if ($groupExists) {
        $vmExists = @(Invoke-AzCli -Arguments @('vm', 'list', '--resource-group', $ResourceGroup, '--output', 'json') | Where-Object { $_ -and $_.name -eq $VmName }).Count -gt 0
    }
    $staleDevices = @(Get-AvdEntraDevice -DisplayName $VmName)
    if ($staleDevices.Count -gt 0 -and -not $vmExists) {
        throw "Preflight: Microsoft Entra ID still has a device object named $VmName and no such VM exists here. The join would fail: run Remove-Avd.ps1, or choose another -VmName."
    }
    $user = if ($UserNamePrefix) { Get-AvdUser -UserNamePrefix $UserNamePrefix }   # fails here if the user does not exist
    Write-AvdStep 'preflight' "signed in, provider registered, $VmSize ($($size.Cores) cores) available, image $ImageSku, no stale device"
    if ($PreflightOnly) { return }

    # 2. Resource group, and who gets the desktop (the object ID is used, never shown): the users group,
    #    or with -UserNamePrefix one existing user directly, so nothing is created in Microsoft Entra ID.
    Invoke-AzCli -Arguments @('group', 'create', '--name', $ResourceGroup, '--location', $Location, '--tags', "workload=$script:Workload", 'environment=lab', '--output', 'none') | Out-Null
    if ($user) {
        $principal = @{ Id = $user.id; Type = 'User' }
        Write-AvdStep 'resource group' "$ResourceGroup in $Location, desktop user $($user.displayName) (no group)"
    }
    else {
        $group = Initialize-AvdUserGroup -Name $UsersGroupName
        $principal = @{ Id = $group.id; Type = 'Group' }
        Write-AvdStep 'resource group' "$ResourceGroup in $Location, users group $UsersGroupName"
    }

    # 3. Autoscale needs its role on the subscription before the scaling plan can do anything.
    #    With autoscale off nothing is powered, so no subscription-wide role is created.
    if ($EnableAutoscale) {
        Write-AvdStep 'autoscale role' "Power On Off Contributor for Azure Virtual Desktop: $(Grant-AvdAutoscaleRole)"
    }
    else {
        Write-AvdStep 'autoscale role' 'not granted: autoscale stays off (-EnableAutoscale grants it on the subscription)'
    }

    # 4. Control plane: host pool, application group, workspace, scaling plan, two role assignments. Free of charge.
    #    The service itself must be able to read the host pool before the scaling plan can be attached, so the
    #    template also gives it Power On Off Contributor on this resource group (a new role can take a minute to apply).
    $autoscale = ([bool]$EnableAutoscale).ToString().ToLowerInvariant()
    $controlPlane = @('deployment', 'group', 'create', '--resource-group', $ResourceGroup, '--name', 'avd-controlplane',
        '--template-file', (Join-Path $script:InfraPath 'controlplane.bicep'),
        '--parameters', "usersObjectId=$($principal.Id)", "usersPrincipalType=$($principal.Type)", "avdServicePrincipalId=$(Get-AvdServicePrincipalId)",
        "maxSessionLimit=$MaxSessionLimit", "autoscaleEnabled=$autoscale", '--output', 'none')
    try { Invoke-AzCli -Arguments $controlPlane | Out-Null }
    catch {
        if ("$_" -notmatch 'unable to access host pool') { throw }
        Write-AvdStep 'control plane' 'the service cannot read the host pool yet (new role still applying): retrying in 60 s'
        Start-Sleep -Seconds 60
        Invoke-AzCli -Arguments $controlPlane | Out-Null
    }
    $hostPool = Resolve-AvdHostPoolName -ResourceGroup $ResourceGroup
    Write-AvdStep 'control plane' "host pool $hostPool, app group, workspace, scaling plan (autoscale $(if ($EnableAutoscale) { 'on' } else { 'off' }))"

    $registered = @(Get-AvdSessionHost -ResourceGroup $ResourceGroup -HostPool $hostPool | Where-Object { $_.Name -like "$VmName*" })
    if ($registered.Count -gt 0) {
        Write-AvdStep 'session host' "$VmName is already registered: nothing to deploy"
    }
    else {
        # 5. The registration key: asked for now, kept in memory, handed over in the environment.
        $key = Invoke-AzRest -Method post -Url (Get-AvdArmUrl -ResourceGroup $ResourceGroup -Path "hostPools/$hostPool/retrieveRegistrationToken")
        if (-not (Get-AvdProperty $key 'token')) { throw 'The host pool returned no registration key.' }
        Write-AvdStep 'registration' "key valid until $((ConvertTo-AvdUtc $key.expirationTime).ToString('HH:mm')) UTC, kept in memory only"

        # 6. Session host: network, VM, Microsoft Entra join, agent. This is the part that takes minutes.
        Write-AvdStep 'session host' "$VmName ($VmSize, $ImageSku): network, VM, Entra join, agent"
        $settings = [ordered]@{
            AVD_VM_NAME = $VmName; AVD_VM_SIZE = $VmSize; AVD_IMAGE_SKU = $ImageSku; AVD_LICENSE_TYPE = $LicenseType
            AVD_ADMIN_PASSWORD = Get-AvdRandomPassword; AVD_REGISTRATION_TOKEN = $key.token
        }
        try {
            foreach ($name in $settings.Keys) { Set-Item -Path "Env:$name" -Value $settings[$name] }
            Invoke-AzCli -Arguments @('deployment', 'group', 'create', '--resource-group', $ResourceGroup, '--name', 'avd-sessionhost',
                '--parameters', (Join-Path $script:InfraPath 'sessionhost.bicepparam'), '--output', 'none') | Out-Null
        }
        catch {
            $said = Get-AvdRunCommandOutput -ResourceGroup $ResourceGroup -VmName $VmName
            if ($said) { Write-AvdStep 'session host' "the registration script said: $said" }
            throw
        }
        finally {
            foreach ($name in $settings.Keys) { Remove-Item -Path "Env:$name" -ErrorAction SilentlyContinue }
            $key = $null; $settings = $null
        }

        # 7. Registered and healthy? Then restart once, as Learn says, and wait for a heartbeat sent after it.
        Wait-AvdSessionHost -ResourceGroup $ResourceGroup -HostPool $hostPool -Name $VmName | Out-Null
        if (-not $SkipRestart) {
            Write-AvdStep 'restart' "$VmName, once, after the first Available"
            $restartedAt = (Get-Date).ToUniversalTime()
            Invoke-AzCli -Arguments @('vm', 'restart', '--resource-group', $ResourceGroup, '--name', $VmName, '--output', 'none') | Out-Null
            Wait-AvdSessionHost -ResourceGroup $ResourceGroup -HostPool $hostPool -Name $VmName -HeartbeatAfter $restartedAt | Out-Null
        }
    }

    # 8. The chain decides whether this deployment is done.
    $links = @(Test-AvdChain -ResourceGroup $ResourceGroup -HostPool $hostPool)
    $failed = @($links | Where-Object { $_.Result -eq 'FAIL' })
    $skipped = @($links | Where-Object { $_.Result -eq 'SKIP' })
    $passed = @($links | Where-Object { $_.Result -eq 'PASS' })
    Write-AvdStep 'chain' "$($passed.Count) of $($links.Count) links pass$(if ($skipped.Count) { ", $($skipped.Count) skipped (autoscale off)" })"
    if ($failed.Count) { throw "Deployed, but the chain is broken: $(($failed | ForEach-Object { "$($_.Link) ($($_.Detail))" }) -join '; ')" }
    Write-AvdStep 'done' "in $($script:Clock.Elapsed.ToString('mm\:ss')) minutes"
}

function Remove-AvdDeployment {
    <#
    .SYNOPSIS
    Tears everything down: the resource group, the Microsoft Entra device objects of its session hosts
    (a resource group delete leaves them behind) and the demo group. Safe to run twice.
    #>
    [CmdletBinding(SupportsShouldProcess)]
    param(
        [Parameter(Mandatory, Position = 0)] [string] $ResourceGroup,
        [string[]] $VmName = @('avd-desk-0'),
        [string] $UsersGroupName = 'sg-contoso-order-desk',
        [switch] $Force
    )
    $script:Clock.Restart()
    $names = @($VmName)
    if ((Invoke-AzCli -Arguments @('group', 'exists', '--name', $ResourceGroup) -Text) -eq 'true') {
        $resourceGroupInfo = Invoke-AzCli -Arguments @('group', 'show', '--name', $ResourceGroup, '--output', 'json')
        if ((Get-AvdProperty (Get-AvdProperty $resourceGroupInfo 'tags') 'workload') -ne $script:Workload -and -not $Force) {
            throw "Resource group $ResourceGroup does not carry the tag workload=$script:Workload, so Deploy-Avd.ps1 did not create it. Nothing was deleted (use -Force if you are sure)."
        }
        $names += @(Invoke-AzCli -Arguments @('vm', 'list', '--resource-group', $ResourceGroup, '--output', 'json') | Where-Object { $_ } | ForEach-Object { $_.name })
        if ($PSCmdlet.ShouldProcess($ResourceGroup, 'delete the resource group and everything in it')) {
            Write-AvdStep 'resource group' "deleting $ResourceGroup (this takes a few minutes)"
            Invoke-AzCli -Arguments @('group', 'delete', '--name', $ResourceGroup, '--yes', '--output', 'none') | Out-Null
        }
    }
    $devices = 0
    foreach ($name in ($names | Select-Object -Unique)) { $devices += Remove-AvdEntraDevice -DisplayName $name }
    Write-AvdStep 'entra devices' "$devices device object(s) removed"

    $groupRemoved = $false
    $group = Get-AvdUserGroup -Name $UsersGroupName
    if ($group -and (Get-AvdProperty $group 'description') -eq $script:GroupMarker) {
        if ($PSCmdlet.ShouldProcess($UsersGroupName, 'delete the demo group')) {
            Invoke-AzRest -Method delete -Url "$script:Graph/groups/$($group.id)" | Out-Null
            $groupRemoved = $true
        }
    }
    $roles = Revoke-AvdAutoscaleRole
    Write-AvdStep 'autoscale role' "$roles role assignment(s) of this demo removed from the subscription"

    Write-AvdStep 'users group' $(if ($groupRemoved) { "$UsersGroupName removed" } elseif ($group) { "$UsersGroupName kept: this demo did not create it" } else { 'none to remove' })

    [pscustomobject]@{
        PSTypeName          = 'ContosoAvd.Teardown'
        ResourceGroup       = $ResourceGroup
        ResourceGroupExists = (Invoke-AzCli -Arguments @('group', 'exists', '--name', $ResourceGroup) -Text) -eq 'true'
        EntraDevicesLeft    = @($names | Select-Object -Unique | ForEach-Object { Get-AvdEntraDevice -DisplayName $_ }).Count
        UsersGroupLeft      = [bool](Get-AvdUserGroup -Name $UsersGroupName)
        DemoRoleLeft        = @(Get-AvdAutoscaleAssignment -PrincipalId (Get-AvdServicePrincipalId) | Where-Object {
                (Get-AvdProperty $_ 'description') -eq $script:RoleMarker }).Count -gt 0
    }
}

#endregion

Export-ModuleMember -Function Get-AvdHostPool, Get-AvdSessionHost, Get-AvdSessionHostHealth, Get-AvdScalingPlan, Set-AvdDrainMode, Test-AvdChain,
    Add-AvdGroupMember, Invoke-AvdDeployment, Remove-AvdDeployment
