param(
    [int]$Port = 8501,
    [string]$Password = ""
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectRoot

if (-not (Test-Path ".\.venv\Scripts\python.exe")) {
    Write-Host "Creating local virtual environment..."
    python -m venv .venv
}

if (-not $Password) {
    $secure = Read-Host "Set APP_PASSWORD for external access" -AsSecureString
    $plain = [Runtime.InteropServices.Marshal]::PtrToStringAuto(
        [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
    )
    $Password = $plain
}

if (-not $Password) {
    throw "APP_PASSWORD cannot be empty for public serving."
}

$env:APP_PASSWORD = $Password

.\.venv\Scripts\python.exe -m pip install -r requirements.txt

if (-not (Test-Path ".\model\artifacts\PASS.joblib")) {
    .\.venv\Scripts\python.exe -m model.train_model
}

Write-Host ""
Write-Host "Starting Streamlit on 0.0.0.0:$Port"
Write-Host "LAN URL will usually be: http://<this-computer-ip>:$Port"
Write-Host "For internet access, use router port forwarding or a tunnel to this port."
Write-Host ""

.\.venv\Scripts\python.exe -m streamlit run app.py `
    --server.address 0.0.0.0 `
    --server.port $Port `
    --server.headless true `
    --browser.gatherUsageStats false
