param(
  [ValidateSet("core", "observability", "siem", "backup")]
  [string[]]$Profiles = @("core")
)

$ErrorActionPreference = "Stop"
$profileArgs = @()
foreach ($p in $Profiles) {
  $profileArgs += "--profile"
  $profileArgs += $p
}

Write-Host "Starting profiles: $($Profiles -join ', ')"
docker compose --env-file .env.example -f compose/docker-compose.yml @profileArgs up -d
