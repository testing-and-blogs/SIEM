param(
  [string]$CondaEnv = "siem-api"
)

$ErrorActionPreference = "Stop"

function Invoke-Checked {
  param([string]$Cmd)
  Invoke-Expression $Cmd
  if ($LASTEXITCODE -ne 0) {
    throw "Command failed with exit code ${LASTEXITCODE}: $Cmd"
  }
}

$envExists = (conda env list | Select-String -Pattern "^\s*$CondaEnv\s").Length -gt 0
if (-not $envExists) {
  Write-Host "Creating conda env: $CondaEnv"
  Invoke-Checked "conda create -y -n $CondaEnv python=3.12"
}

Write-Host "Installing management-api dependencies in conda env..."
Invoke-Checked "conda run -n $CondaEnv python -m pip install -r management-api/requirements.txt"

$dbPath = Join-Path $PWD "management-api\smoke_test.db"
if (Test-Path $dbPath) {
  Remove-Item -Force $dbPath
}

$dbPathUrl = ($dbPath -replace "\\", "/")
$env:MANAGEMENT_DATABASE_URL = "sqlite+pysqlite:///$dbPathUrl"
$env:PYTHONPATH = "$PWD\management-api"
$env:AUTH_ENABLED = "true"

Write-Host "Running Alembic migrations..."
Invoke-Checked "conda run -n $CondaEnv python -c `"import os; os.chdir('management-api'); from alembic.config import main; main(argv=['-c','alembic.ini','upgrade','head'])`""

Write-Host "Running Sprint 3 API smoke checks..."
Invoke-Checked "conda run -n $CondaEnv python scripts/sprint3_smoke.py"

Write-Host "Sprint 3 acceptance checks passed."
