# Start backend from project root using venv
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Push-Location $root
$venv = Join-Path $root 'backend\.venv\Scripts\python.exe'
if (Test-Path $venv) {
    & $venv -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
} else {
    Write-Error "Venv python not found at $venv. Activate venv manually or create .venv in backend folder."
}
Pop-Location
