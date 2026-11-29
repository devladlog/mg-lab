# Runs INSIDE the session host (Windows PowerShell 5.1, as SYSTEM) through a managed Run Command.
# It does what Microsoft Learn describes under "Register session hosts to a host pool", command line tab:
# make sure the VM is joined, download the agent and the boot loader, install the agent with the
# registration key, then the boot loader. sessionhost.bicep loads this file with loadTextContent().
param(
    [Parameter(Mandatory = $true)] [string] $RegistrationToken,
    [string] $WorkDir = (Join-Path $env:SystemRoot 'Temp\avd-agent')
)

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'   # the progress bar makes downloads in Windows PowerShell very slow

# The two download links are the ones on Learn (they always point at the current production version).
$AgentUri = 'https://go.microsoft.com/fwlink/?linkid=2310011'
$BootLoaderUri = 'https://go.microsoft.com/fwlink/?linkid=2311028'
$AgentKey = 'HKLM:\SOFTWARE\Microsoft\RDInfraAgent'

function Test-AgentRegistered {
    $agent = Get-ItemProperty -Path $AgentKey -ErrorAction SilentlyContinue
    return [bool]($agent -and $agent.IsRegistered -eq 1)
}

function Get-JoinStatus {
    # dsregcmd prints "AzureAdJoined : YES" once the AADLoginForWindows extension has joined the device
    return (& dsregcmd.exe /status | Out-String)
}

function Test-EntraJoined {
    param([int] $Attempts = 6, [int] $DelaySeconds = 20)
    for ($i = 1; $i -le $Attempts; $i++) {
        if ((Get-JoinStatus) -match 'AzureAdJoined\s*:\s*YES') { return $true }
        if ($i -lt $Attempts) { Start-Sleep -Seconds $DelaySeconds }
    }
    return $false
}

function Test-MsiFile {
    # An MSI is an OLE compound file: it starts with D0 CF 11 E0 A1 B1 1A E1. An error page does not.
    param([string] $Path)
    $magic = 0xD0, 0xCF, 0x11, 0xE0, 0xA1, 0xB1, 0x1A, 0xE1
    $stream = [System.IO.File]::OpenRead($Path)
    try {
        $head = New-Object byte[] 8
        if ($stream.Read($head, 0, 8) -ne 8) { return $false }
    }
    finally { $stream.Dispose() }
    return (($head -join ',') -eq ($magic -join ','))
}

function Save-Installer {
    param([string] $Uri, [string] $Path)
    Invoke-WebRequest -Uri $Uri -OutFile $Path -UseBasicParsing
    Unblock-File -Path $Path
    if (-not (Test-MsiFile -Path $Path)) { throw "What $Uri returned is not a Windows Installer package." }
}

function Install-Msi {
    param([string] $Path, [string[]] $Property = @())
    $log = "$Path.log"
    # /lwe = warnings and errors only: a full log would also write the registration key to disk
    $arguments = @('/i', "`"$Path`"", '/quiet', '/norestart', '/lwe', "`"$log`"") + $Property
    $process = Start-Process -FilePath 'msiexec.exe' -ArgumentList $arguments -Wait -PassThru
    # 0 = installed, 3010 = installed and a restart is needed (Deploy-Avd.ps1 restarts the VM later)
    if ($process.ExitCode -notin 0, 3010) { throw "msiexec failed with exit code $($process.ExitCode) for $(Split-Path $Path -Leaf); see $log" }
}

function Wait-AgentRegistered {
    param([int] $TimeoutSeconds = 300, [int] $DelaySeconds = 10)
    $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
    while ((Get-Date) -lt $deadline) {
        if (Test-AgentRegistered) { return $true }
        Start-Sleep -Seconds $DelaySeconds
    }
    return (Test-AgentRegistered)
}

function Invoke-Registration {
    param([Parameter(Mandatory = $true)] [string] $Token, [Parameter(Mandatory = $true)] [string] $Directory)
    if (Test-AgentRegistered) {
        Write-Output 'Already registered to a host pool: nothing to do.'
        return
    }
    if (-not (Test-EntraJoined)) {
        throw 'This VM is not joined to Microsoft Entra ID (dsregcmd /status). Check the AADLoginForWindows extension first.'
    }
    New-Item -ItemType Directory -Path $Directory -Force | Out-Null
    $agent = Join-Path $Directory 'RDAgent.msi'
    $bootLoader = Join-Path $Directory 'RDAgentBootLoader.msi'
    Save-Installer -Uri $AgentUri -Path $agent
    Save-Installer -Uri $BootLoaderUri -Path $bootLoader

    Install-Msi -Path $agent -Property @("REGISTRATIONTOKEN=$Token")
    Install-Msi -Path $bootLoader
    Write-Output 'Agent and boot loader installed.'

    if (Wait-AgentRegistered) {
        Write-Output 'The agent reports IsRegistered = 1.'
    }
    else {
        # Not fatal here: Deploy-Avd.ps1 waits for the session host to become Available and is the judge.
        Write-Output 'Installed, but the agent has not registered yet. If it stays that way, look for event 3277 in the Application log.'
    }
}

# Run when executed as a script (the Run Command does that); stay quiet when dot-sourced by the tests.
if ($MyInvocation.InvocationName -ne '.') { Invoke-Registration -Token $RegistrationToken -Directory $WorkDir }
