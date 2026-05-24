param(
    [string]$LocalUrl = "http://127.0.0.1:8501"
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$ToolsDir = Join-Path $ProjectRoot "tools"
$Cloudflared = Join-Path $ToolsDir "cloudflared.exe"
$DownloadUrl = "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe"

New-Item -ItemType Directory -Force -Path $ToolsDir | Out-Null

if (-not (Test-Path $Cloudflared)) {
    Write-Host "Downloading cloudflared..."
    Invoke-WebRequest -Uri $DownloadUrl -OutFile $Cloudflared
}

Write-Host "Starting temporary public HTTPS tunnel for $LocalUrl"
Write-Host "Keep this window/process running while the link is in use."
Write-Host ""

& $Cloudflared tunnel --url $LocalUrl
