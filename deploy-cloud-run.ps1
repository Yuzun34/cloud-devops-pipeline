param(
    [Parameter(Mandatory)]
    [ValidatePattern('^[a-z][a-z0-9-]{4,28}[a-z0-9]$')]
    [string]$ProjectId,
    [switch]$CheckOnly,
    [switch]$Public
)

$ErrorActionPreference = 'Stop'
$region = 'europe-west1'
$service = 'cloud-devops-pipeline'
$repo = 'cloud-devops-repo'
$registry = "$region-docker.pkg.dev"
$runtime = "$service-sa@$ProjectId.iam.gserviceaccount.com"
$billingUrl = "https://console.cloud.google.com/billing/linkedaccount?project=$ProjectId"

function Invoke-GoogleCloud {
    & gcloud.cmd @args "--project=$ProjectId" --quiet
    if ($LASTEXITCODE -ne 0) { throw "gcloud komutu basarisiz: $($args[0]) $($args[1])" }
}

function Invoke-ProjectDocker {
    & docker.exe @args
    if ($LASTEXITCODE -ne 0) { throw "Docker komutu basarisiz: $($args[0])" }
}

$oldPath = $env:Path
try {
    if (-not (Get-Command gcloud.cmd -ErrorAction SilentlyContinue)) {
        $env:Path = "$env:LOCALAPPDATA\Google\Cloud SDK\google-cloud-sdk\bin;$oldPath"
    }
    if (-not (Get-Command gcloud.cmd -ErrorAction SilentlyContinue)) {
        throw 'Google Cloud CLI kurulmali. https://cloud.google.com/sdk/docs/install'
    }
    $account = Invoke-GoogleCloud auth list --filter=status:ACTIVE '--format=value(account)'
    if (-not $account) { Invoke-GoogleCloud auth login }
    $engine = Invoke-ProjectDocker context inspect --format '{{.Endpoints.docker.Host}}'
    Invoke-ProjectDocker version --format 'Docker {{.Server.Version}}'
    $billing = Invoke-GoogleCloud billing projects describe $ProjectId '--format=value(billingEnabled)'
    Write-Host "Project: $ProjectId | Billing: $billing | Region: $region"
    if ($billing -ne 'True') {
        throw "Faturalandirma kapali. Bu projeye etkin bir hesap baglayip tekrar dene: $billingUrl"
    }
    if ($CheckOnly) { return }

    Invoke-GoogleCloud services enable run.googleapis.com artifactregistry.googleapis.com iam.googleapis.com
    $accounts = Invoke-GoogleCloud iam service-accounts list '--format=value(email)'
    if ($runtime -notin $accounts) {
        Invoke-GoogleCloud iam service-accounts create "$service-sa" '--display-name=Cloud Run runtime'
    }
    $repos = Invoke-GoogleCloud artifacts repositories list "--location=$region" '--format=value(name.basename())'
    if ($repo -notin $repos) {
        Invoke-GoogleCloud artifacts repositories create $repo --repository-format=docker "--location=$region"
    }

    $tag = (Get-Date).ToUniversalTime().ToString('yyyyMMdd-HHmmss')
    $image = "$registry/$ProjectId/$repo/${service}:$tag"
    Invoke-ProjectDocker build --platform linux/amd64 -t $image -t "${service}:local" $PSScriptRoot

    # Use gcloud's credential helper for this push only. No key file or saved token.
    $config = Join-Path ([IO.Path]::GetTempPath()) ("cloud-docker-" + [guid]::NewGuid())
    New-Item -ItemType Directory -Path $config | Out-Null
    $file = Join-Path $config 'config.json'
    try {
        @{credHelpers = @{$registry = 'gcloud'}} | ConvertTo-Json | Set-Content -LiteralPath $file -Encoding ASCII
        Invoke-ProjectDocker --config $config --host $engine push $image
    } finally {
        if (Test-Path -LiteralPath $file) { Remove-Item -LiteralPath $file }
        [IO.Directory]::Delete($config, $false)
    }

    $access = if ($Public) { '--allow-unauthenticated' } else { '--no-allow-unauthenticated' }
    Invoke-GoogleCloud run deploy $service "--region=$region" "--image=$image" `
        "--service-account=$runtime" --invoker-iam-check $access `
        --port=8080 --cpu=1 --memory=512Mi --min-instances=0 --max-instances=1 `
        "--update-env-vars=APP_ENV=production,GCP_REGION=$region"
    $url = Invoke-GoogleCloud run services describe $service "--region=$region" '--format=value(status.url)'
    if ($url -notmatch '^https://[a-z0-9.-]+\.run\.app$') { throw 'Cloud Run URL alinamadi.' }
    $expected = if ($Public) { '200' } else { '401','403' }
    for ($attempt = 0; $attempt -lt 10; $attempt++) {
        $code = & curl.exe -sS -o NUL -w '%{http_code}' "$url/health"
        if ($code -in $expected) { break }
        Start-Sleep -Seconds 3
    }
    if ($code -notin $expected) { throw "Anonim erisim kontrolu basarisiz: HTTP $code" }
    $headers = @{}
    if (-not $Public) {
        $token = Invoke-GoogleCloud auth print-identity-token
        $headers.Authorization = "Bearer $token"
    }
    $health = Invoke-RestMethod "$url/health" -Headers $headers -MaximumRedirection 0
    if ($health.status -ne 'healthy') { throw 'Cloud Run saglik kontrolu basarisiz.' }
    Write-Host "Cloud Run: $url | /health: healthy | Anonymous: HTTP $code"
    if ($Public) { Write-Host "Swagger UI: $url/docs" }
    Write-Host "Console: https://console.cloud.google.com/run/detail/$region/$service/metrics?project=$ProjectId"
} finally {
    $env:Path = $oldPath
}
