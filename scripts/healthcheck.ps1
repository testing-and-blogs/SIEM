$ErrorActionPreference = "Stop"

Write-Host "Container health summary"
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

Write-Host ""
Write-Host "Quick endpoint checks (best-effort):"

$nginxPort = if ($env:NGINX_HTTP_PORT) { $env:NGINX_HTTP_PORT } else { "80" }

$checks = @(
  @{ Name = "Nginx"; Url = "http://localhost:$nginxPort/healthz" },
  @{ Name = "Keycloak"; Url = "http://localhost:8081/health/ready" }
)

foreach ($c in $checks) {
  try {
    $resp = Invoke-WebRequest -Uri $c.Url -UseBasicParsing -TimeoutSec 5
    Write-Host "OK  - $($c.Name): $($resp.StatusCode)"
  } catch {
    Write-Host "FAIL- $($c.Name): $($_.Exception.Message)"
  }
}
