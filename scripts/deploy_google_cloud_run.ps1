param(
    [Parameter(Mandatory = $true)]
    [string]$ProjectId,

    [string]$Region = "europe-north1",
    [string]$ServiceName = "kneartrose-decision-support",
    [string]$Password = "hsykort2026"
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectRoot

if (-not (Get-Command gcloud -ErrorAction SilentlyContinue)) {
    throw "Google Cloud CLI (gcloud) is not installed. Install it first: https://cloud.google.com/sdk/docs/install"
}

gcloud config set project $ProjectId
gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com

gcloud run deploy $ServiceName `
    --source . `
    --region $Region `
    --allow-unauthenticated `
    --set-env-vars "APP_PASSWORD=$Password" `
    --memory 2Gi `
    --cpu 1 `
    --timeout 300

Write-Host ""
Write-Host "Google Cloud Run URL:"
gcloud run services describe $ServiceName --region $Region --format "value(status.url)"
