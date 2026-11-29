# Script to upload .env secrets to Cloudflare Workers via Wrangler CLI

$ErrorActionPreference = "Stop"

if (-not (Test-Path ".env")) {
    Write-Error ".env file not found in current directory."
    exit 1
}

Write-Host "Reading secrets from .env..." -ForegroundColor Cyan

# Parse .env
$envVars = @{}
Get-Content ".env" | ForEach-Object {
    $line = $_.Trim()
    if ($line -and -not $line.StartsWith("#") -and ($line -match "^([^=]+)=(.*)$")) {
        $key = $matches[1].Trim()
        $val = $matches[2].Trim()
        $envVars[$key] = $val
    }
}

$secretKeys = @("GROQ_API_KEY", "HF_TOKEN", "KAGGLE_USERNAME", "KAGGLE_KEY")

foreach ($key in $secretKeys) {
    if ($envVars.ContainsKey($key) -and $envVars[$key]) {
        $secretVal = $envVars[$key]
        Write-Host "Putting secret $key into Cloudflare..." -ForegroundColor Yellow
        $secretVal | npx wrangler secret put $key
        if ($LASTEXITCODE -eq 0) {
            Write-Host " Successfully uploaded secret $key" -ForegroundColor Green
        } else {
            Write-Warning "Failed to upload secret $key"
        }
    } else {
        Write-Host "Skipping $key (empty or not present in .env)" -ForegroundColor Gray
    }
}

Write-Host "Cloudflare secrets setup complete." -ForegroundColor Green
