# Pester 5+: the prepare script talks to the Dataverse Web API only through Invoke-RestMethod, which is mocked here.
BeforeAll {
    $script:Script = Join-Path $PSScriptRoot '..' '..' 'src' 'scripts' 'Prepare-RequestDemo.ps1'
    $script:Url = 'https://contoso-dev.crm4.dynamics.com'
    function script:NewState([object[]] $History = @(), [object[]] $Old = @()) {
        $global:PrepCalls = [System.Collections.Generic.List[object]]::new()
        $global:PrepHistory = $History
        $global:PrepOld = $Old
    }
    function script:Respond($Method, $Uri, $Headers, $Body) {
        $global:PrepCalls.Add([pscustomobject]@{ Method = $Method; Uri = $Uri; Headers = $Headers; Body = if ($Body) { $Body | ConvertFrom-Json } })
        switch -Regex ($Uri) {
            'systemusers\?' { return @{ value = @(@{ systemuserid = '00000000-0000-0000-0000-0000000000a1'; fullname = 'Alex Demo'; azureactivedirectoryobjectid = '00000000-0000-0000-0000-0000000000b1' }) } }
            'legacyref eq null' { return @{ value = $global:PrepOld } }
            "legacyref eq 'DEMO-HISTORY'" { return @{ value = $global:PrepHistory } }
            'cpr_catalogitems\?' { return @{ value = @(@{ cpr_catalogitemid = '00000000-0000-0000-0000-0000000000c1'; cpr_name = 'Safety helmet, class E'; cpr_sku = 'PPE-0001'; cpr_unitprice = 18.5 }) } }
            'cpr_costcentres\?' { return @{ value = @(@{ cpr_costcentreid = '00000000-0000-0000-0000-0000000000d1'; cpr_code = 'OPS-LIS-01' }) } }
            '\$count=true' { return @{ '@odata.count' = 1502; value = @() } }
            'cpr_purchaserequests$' { return @{ cpr_purchaserequestid = '00000000-0000-0000-0000-0000000000e1' } }
            default { return @{} }
        }
    }
}

AfterAll { Remove-Variable PrepCalls, PrepHistory, PrepOld -Scope Global -ErrorAction SilentlyContinue }

Describe 'Prepare-RequestDemo' {
    BeforeEach {
        $env:DATAVERSE_ACCESS_TOKEN = 'test-token'
        Mock Invoke-RestMethod { Respond $Method $Uri $Headers $Body }
    }

    It 'deletes the requests earlier takes left and creates one history request with one line, as the requester' {
        NewState -Old @(@{ cpr_purchaserequestid = 'x1'; cpr_requestnumber = 'PR-01501'; cpr_title = 'Take 1' }, @{ cpr_purchaserequestid = 'x2'; cpr_requestnumber = 'PR-01502'; cpr_title = 'Take 2' })
        $out = & $Script -EnvironmentUrl $Url -RequesterUpn 'alex.demo@contoso.com'
        ($global:PrepCalls | Where-Object Method -eq 'DELETE').Uri | Should -Be @("$Url/api/data/v9.2/cpr_purchaserequests(x1)", "$Url/api/data/v9.2/cpr_purchaserequests(x2)")
        $posts = @($global:PrepCalls | Where-Object Method -eq 'POST')
        $posts.Count | Should -Be 2
        $posts[0].Uri | Should -BeLike '*/cpr_purchaserequests'
        $posts[0].Body.cpr_legacyref | Should -Be 'DEMO-HISTORY'
        $posts[0].Body.cpr_status | Should -Be 726060004
        $posts[0].Headers['CallerObjectId'] | Should -Be '00000000-0000-0000-0000-0000000000b1'
        $posts[1].Body.'cpr_PurchaseRequestId@odata.bind' | Should -Be '/cpr_purchaserequests(00000000-0000-0000-0000-0000000000e1)'
        $posts[1].Body.cpr_quantity | Should -Be 6
        ([datetime]$posts[1].Body.overriddencreatedon).Date | Should -Be (Get-Date).ToUniversalTime().AddDays(-10).Date
        $out | Should -Contain 'Requests in the environment: 1502'
    }

    It 'keeps part 3A''s demo requests, found by title' {
        $keep = Join-Path $TestDrive 'keep.json'
        '{"requests": [{"title": "Two laptop docking stations"}]}' | Set-Content $keep
        NewState -Old @(@{ cpr_purchaserequestid = 'k1'; cpr_title = 'Two laptop docking stations' }, @{ cpr_purchaserequestid = 'x9'; cpr_title = 'Four-gas detector and 1 more' })
        & $Script -EnvironmentUrl $Url -RequesterUpn 'alex.demo@contoso.com' -KeepTitlesFile $keep | Out-Null
        ($global:PrepCalls | Where-Object Method -eq 'DELETE').Uri | Should -Be "$Url/api/data/v9.2/cpr_purchaserequests(x9)"
    }

    It 'keeps a recent history request, so a second run creates nothing' {
        NewState -History @(@{ cpr_purchaserequestid = 'h1'; cpr_requestnumber = 'PR-00007'; createdon = (Get-Date).ToUniversalTime().AddDays(-10).ToString('o') })
        & $Script -EnvironmentUrl $Url -RequesterUpn 'alex.demo@contoso.com' | Out-Null
        @($global:PrepCalls | Where-Object Method -in 'POST', 'DELETE').Count | Should -Be 0
    }

    It 'replaces a history request that has grown older than the 14-day window can show' {
        NewState -History @(@{ cpr_purchaserequestid = 'h1'; cpr_requestnumber = 'PR-00007'; createdon = (Get-Date).ToUniversalTime().AddDays(-13).ToString('o') })
        & $Script -EnvironmentUrl $Url -RequesterUpn 'alex.demo@contoso.com' | Out-Null
        ($global:PrepCalls | Where-Object Method -eq 'DELETE').Uri | Should -Be "$Url/api/data/v9.2/cpr_purchaserequests(h1)"
        @($global:PrepCalls | Where-Object Method -eq 'POST').Count | Should -Be 2
    }

    It 'only reads and deletes the requester''s own rows' {
        NewState
        & $Script -EnvironmentUrl $Url -RequesterUpn 'alex.demo@contoso.com' | Out-Null
        foreach ($c in $global:PrepCalls | Where-Object { $_.Uri -match 'cpr_purchaserequests\?' -and $_.Uri -notmatch 'count=true' }) {
            $c.Uri | Should -Match '_ownerid_value eq 00000000-0000-0000-0000-0000000000a1'
        }
    }

    It 'sends nothing with -PlanOnly and prints the plan' {
        NewState
        $out = & $Script -EnvironmentUrl $Url -RequesterUpn 'alex.demo@contoso.com' -PlanOnly
        Should -Invoke Invoke-RestMethod -Times 0
        $out | Should -Contain 'POST   cpr_purchaserequests (as the requester)'
        $out | Should -Contain 'POST   cpr_purchaserequestlines (as the requester)'
    }

    It 'refuses to run without a token' {
        $env:DATAVERSE_ACCESS_TOKEN = $null
        { & $Script -EnvironmentUrl $Url -RequesterUpn 'alex.demo@contoso.com' } | Should -Throw '*DATAVERSE_ACCESS_TOKEN*'
    }
}
