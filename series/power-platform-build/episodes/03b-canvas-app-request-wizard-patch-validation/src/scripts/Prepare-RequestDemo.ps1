<#
.SYNOPSIS
    Puts MG Lab DEV in the known state that the part 3B demo starts from. Before the demo, idempotent, run as the lab owner.

.DESCRIPTION
    1. Deletes the requester's own requests that a previous run created: rows without a legacy reference whose title is not
       one of part 3A's demo requests (-KeepTitlesFile, 3A's src/data/alex-demo-requests.json). Their lines go with them:
       Purchase request line has a parental relationship to Purchase request.
    2. Makes sure the requester has exactly one "history" request about 10 days old with one line of the first active
       Safety and PPE catalog item, so the duplicate check has something to find during the demo. The rows are created as the
       requester (Web API impersonation header CallerObjectId with the requester's Entra object id, as part 1B's import does;
       the lab owner is System Administrator) with overriddencreatedon,
       so Created By and Created On are what the app's duplicate check reads.
    3. Prints the state the demo depends on, so you can check it before you start.

    It never signs in: pass a token from your own sign-in in $env:DATAVERSE_ACCESS_TOKEN. With -PlanOnly it only prints
    the requests it would send.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)] [string] $EnvironmentUrl,
    [Parameter(Mandatory)] [string] $RequesterUpn,
    [string] $KeepTitlesFile = (Join-Path $PSScriptRoot '..' '..' '..' '03a-contoso-buy-theme-layout-home' 'src' 'data' 'alex-demo-requests.json'),
    [int] $HistoryDaysAgo = 10,
    [switch] $PlanOnly
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$HistoryTag = 'DEMO-HISTORY'
$SafetyAndPpe = 726060002      # global choice cpr_category, shared schema
$Approved = 726060004          # cpr_status

$Plan = [System.Collections.Generic.List[string]]::new()

function Invoke-Dv {
    param([string] $Method, [string] $Path, [object] $Body, [hashtable] $Headers = @{})
    $uri = "$($EnvironmentUrl.TrimEnd('/'))/api/data/v9.2/$Path"
    if ($PlanOnly) {
        $who = if ($Headers.ContainsKey('CallerObjectId')) { ' (as the requester)' } else { '' }
        $Plan.Add(("{0,-6} {1}{2}" -f $Method, $Path, $who))
        return $null
    }
    $h = @{ Authorization = "Bearer $env:DATAVERSE_ACCESS_TOKEN"; 'OData-Version' = '4.0'; Accept = 'application/json'; Prefer = 'return=representation' }
    foreach ($k in $Headers.Keys) { $h[$k] = $Headers[$k] }
    $request = @{ Method = $Method; Uri = $uri; Headers = $h }
    if ($null -ne $Body) { $request.Body = ($Body | ConvertTo-Json -Depth 5); $request.ContentType = 'application/json' }
    Invoke-RestMethod @request
}

if (-not $PlanOnly -and -not $env:DATAVERSE_ACCESS_TOKEN) { throw 'Set $env:DATAVERSE_ACCESS_TOKEN first (az account get-access-token --resource <environment url>).' }

$upn = $RequesterUpn.Replace("'", "''")
$user = Invoke-Dv GET "systemusers?`$filter=internalemailaddress eq '$upn'&`$select=systemuserid,fullname,azureactivedirectoryobjectid"
$userId = if ($PlanOnly) { '00000000-0000-0000-0000-000000000001' } else { @($user.value)[0].systemuserid }
$objectId = if ($PlanOnly) { '00000000-0000-0000-0000-000000000002' } else { @($user.value)[0].azureactivedirectoryobjectid }
if (-not $userId) { throw "No Dataverse user for $RequesterUpn in this environment." }

# 1. Requests from earlier runs (part 3A's demo requests stay: the home screen shows them)
$keepTitles = @(if (Test-Path $KeepTitlesFile) { (Get-Content $KeepTitlesFile -Raw | ConvertFrom-Json).requests.title })
$old = Invoke-Dv GET "cpr_purchaserequests?`$filter=_ownerid_value eq $userId and cpr_legacyref eq null&`$select=cpr_purchaserequestid,cpr_requestnumber,cpr_title"
foreach ($r in @(if ($old) { $old.value })) {
    if ($keepTitles -contains $r.cpr_title) { continue }
    Invoke-Dv DELETE "cpr_purchaserequests($($r.cpr_purchaserequestid))" | Out-Null
}

# 2. One history request, about $HistoryDaysAgo days old
$history = Invoke-Dv GET "cpr_purchaserequests?`$filter=_ownerid_value eq $userId and cpr_legacyref eq '$HistoryTag'&`$select=cpr_purchaserequestid,cpr_requestnumber,createdon"
$keep = $null
foreach ($r in @(if ($history) { $history.value })) {
    if (-not $keep -and ([datetime]$r.createdon) -gt (Get-Date).ToUniversalTime().AddDays(-($HistoryDaysAgo + 2))) { $keep = $r }
    else { Invoke-Dv DELETE "cpr_purchaserequests($($r.cpr_purchaserequestid))" | Out-Null }
}
$item = Invoke-Dv GET "cpr_catalogitems?`$filter=cpr_active eq true and cpr_category eq $SafetyAndPpe&`$orderby=cpr_sku&`$top=1&`$select=cpr_catalogitemid,cpr_name,cpr_sku,cpr_unitprice"
$centre = Invoke-Dv GET "cpr_costcentres?`$orderby=cpr_code&`$top=1&`$select=cpr_costcentreid,cpr_code"
if (-not $keep) {
    $when = (Get-Date).ToUniversalTime().AddDays(-$HistoryDaysAgo).ToString('yyyy-MM-ddTHH:mm:ssZ')
    $asRequester = @{ 'CallerObjectId' = $objectId }
    $i = if ($PlanOnly) { [pscustomobject]@{ cpr_catalogitemid = '00000000-0000-0000-0000-000000000041'; cpr_name = 'first Safety and PPE item'; cpr_unitprice = 1 } } else { @($item.value)[0] }
    $c = if ($PlanOnly) { [pscustomobject]@{ cpr_costcentreid = '00000000-0000-0000-0000-000000000031' } } else { @($centre.value)[0] }
    $req = Invoke-Dv POST 'cpr_purchaserequests' @{
        cpr_title = "$($i.cpr_name) for the crew"; cpr_legacyref = $HistoryTag; cpr_status = $Approved
        cpr_requestedby = 'Alex Demo'; overriddencreatedon = $when
        'cpr_CostCentreId@odata.bind' = "/cpr_costcentres($($c.cpr_costcentreid))"
    } $asRequester
    $reqId = if ($PlanOnly) { '00000000-0000-0000-0000-000000000051' } else { $req.cpr_purchaserequestid }
    Invoke-Dv POST 'cpr_purchaserequestlines' @{
        cpr_name = $i.cpr_name; cpr_quantity = 6; cpr_unitprice = $i.cpr_unitprice; overriddencreatedon = $when
        'cpr_PurchaseRequestId@odata.bind' = "/cpr_purchaserequests($reqId)"
        'cpr_CatalogItemId@odata.bind' = "/cpr_catalogitems($($i.cpr_catalogitemid))"
    } $asRequester | Out-Null
}

if ($PlanOnly) {
    Write-Output "Plan for $EnvironmentUrl (nothing is sent):"
    $Plan
    return
}

# 3. The state the demo starts from
$count = Invoke-Dv GET 'cpr_purchaserequests?$count=true&$top=1&$select=cpr_purchaserequestid'
$h = @((Invoke-Dv GET "cpr_purchaserequests?`$filter=_ownerid_value eq $userId and cpr_legacyref eq '$HistoryTag'&`$select=cpr_requestnumber,createdon").value)
$it = @($item.value)
Write-Output ("Requests in the environment: {0}" -f $count.'@odata.count')
if ($h.Count -eq 1 -and $it.Count -eq 1) {
    Write-Output ("History request: {0} created {1:yyyy-MM-dd}, item {2} ({3})" -f $h[0].cpr_requestnumber, [datetime]$h[0].createdon, $it[0].cpr_name, $it[0].cpr_sku)
} else {
    Write-Output ("History request: NOT READY ({0} history rows, {1} Safety and PPE items): do not record" -f $h.Count, $it.Count)
}
Write-Output ("First cost centre: {0}" -f @($centre.value)[0].cpr_code)
