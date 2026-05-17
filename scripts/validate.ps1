param(
  [string]$ComposeFile = "compose/docker-compose.yml"
)

$ErrorActionPreference = "Stop"

function Invoke-External {
  param(
    [string]$Label,
    [string]$Command
  )

  Write-Host $Label
  Invoke-Expression $Command
  if ($LASTEXITCODE -ne 0) {
    throw "$Label failed with exit code $LASTEXITCODE"
  }
}

Invoke-External -Label "Validating Docker Compose file..." -Command "docker compose --env-file .env.example -f $ComposeFile config | Out-Null"
Invoke-External -Label "Validating nginx config..." -Command "docker run --rm -v `"${PWD}/nginx/nginx.conf:/etc/nginx/nginx.conf:ro`" nginx:1.27-alpine nginx -t | Out-Null"

Write-Host "Validating Keycloak realm JSON..."
Get-Content -Raw "${PWD}/keycloak/realm/siem-platform-realm.json" | ConvertFrom-Json | Out-Null

if (Get-Command python -ErrorAction SilentlyContinue) {
  Invoke-External -Label "Validating management-api Python syntax..." -Command "python -m compileall management-api/app | Out-Null"
} else {
  Write-Host "Skipping management-api syntax check: python not available in PATH."
}

Write-Host "Validation successful."
