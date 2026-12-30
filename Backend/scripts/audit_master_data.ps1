param(
    [ValidateRange(1, 10000)][int]$PageSize = 10000,
    [ValidateRange(1, 4)][int]$Concurrency = 2,
    [string]$OutputPath = (Join-Path $PSScriptRoot '../../docs/data-gov-master-audit.json'),
    [string]$Python = (Join-Path $PSScriptRoot '../.venv/Scripts/python.exe')
)

$ErrorActionPreference = 'Stop'
$environmentFile = Join-Path $PSScriptRoot '../.env'
$key = $env:DATA_GOV_IN_API_KEY
if (-not $key) { $key = $env:DATA_GOV_API_KEY }
if (-not $key -and (Test-Path $environmentFile)) {
    $line = Get-Content $environmentFile | Where-Object { $_ -match '^\s*(DATA_GOV_IN_API_KEY|DATA_GOV_API_KEY)\s*=' } | Select-Object -First 1
    if ($line) { $key = ($line -split '=', 2)[1].Trim().Trim('"').Trim("'") }
}
if (-not $key) { throw 'No data.gov.in API key configured.' }
if (-not (Test-Path $Python)) { throw 'Python executable not found. Supply -Python.' }

$resource = 'https://api.data.gov.in/resource/4dbe5667-7b6b-41d7-82af-211562424d9a'
$query = '&fields=CIN,CompanyStateCode,CompanyClass,CompanyRegistrationdate_date,Listingstatus&api-key=' + [uri]::EscapeDataString($key)
try {
    $first = Invoke-RestMethod -Uri ($resource + '?format=json&limit=1' + $query) -TimeoutSec 90
    $total = [long]$first.total
    if ($total -le 0) { throw 'Empty dataset' }
} catch {
    throw 'Could not read dataset metadata from data.gov.in.'
}

$report = & {
    ConvertTo-Json -Compress -InputObject @{ total = $total; page_size = $PageSize }
    $offsets = for ($offset = 0L; $offset -lt $total; $offset += $PageSize) { $offset }
    $offsets | ForEach-Object -Parallel {
        $offset = $_
        $base = $using:resource
        $suffix = $using:query
        $size = $using:PageSize
        $page = $null
        for ($attempt = 0; $attempt -lt 4; $attempt++) {
            try {
                $page = Invoke-RestMethod -Uri ($base + '?format=json&offset=' + $offset + '&limit=' + $size + $suffix) -TimeoutSec 90 -ErrorAction Stop
                break
            } catch {
                if ($attempt -lt 3) { Start-Sleep -Seconds ([math]::Pow(2, $attempt + 1)) }
            }
        }
        if ($null -eq $page) {
            [pscustomobject]@{ offset = $offset; total = 0; records = @(); failed = $true }
        } else {
            [pscustomobject]@{ offset = $offset; total = [long]$page.total; records = @($page.records) }
        }
    } -ThrottleLimit $Concurrency | ForEach-Object { ConvertTo-Json -InputObject $_ -Depth 6 -Compress }
} | & $Python (Join-Path $PSScriptRoot 'audit_master_data.py')

if ($LASTEXITCODE -ne 0 -or -not $report) { throw 'Audit incomplete. No report was saved.' }
Set-Content -LiteralPath $OutputPath -Value ($report -join "`n") -Encoding utf8
Write-Output 'Aggregate audit report saved.'
