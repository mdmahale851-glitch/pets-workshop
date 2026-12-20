$ErrorActionPreference = "Stop"

$AppRoot = Split-Path -Parent $PSScriptRoot
$ServerRoot = Join-Path $AppRoot "server"
$ClientRoot = Join-Path $AppRoot "client"
$RequirementsFile = Join-Path $ServerRoot "requirements.txt"
$VenvRoot = Join-Path $AppRoot ".venv"
$VenvPython = Join-Path $VenvRoot "Scripts/python.exe"

if (-not (Test-Path $RequirementsFile) -or -not (Test-Path (Join-Path $ClientRoot "package-lock.json"))) {
    throw "Run this installer from a checkout containing the app/server and app/client folders."
}

$PythonLauncher = Get-Command py -ErrorAction SilentlyContinue
if ($PythonLauncher) {
    $PythonExecutable = $PythonLauncher.Source
    $PythonPrefix = @("-3")
} else {
    $PythonLauncher = Get-Command python -ErrorAction SilentlyContinue
    if (-not $PythonLauncher) {
        throw "Python 3 is required. Install it from https://www.python.org/downloads/windows/ and try again."
    }
    $PythonExecutable = $PythonLauncher.Source
    $PythonPrefix = @()
}

if (-not (Get-Command npm.cmd -ErrorAction SilentlyContinue)) {
    throw "Node.js LTS is required. Install it from https://nodejs.org/ and try again."
}

Write-Host "Creating the app's local Python environment..."
if (-not (Test-Path $VenvPython)) {
    & $PythonExecutable @PythonPrefix -m venv $VenvRoot
    if ($LASTEXITCODE -ne 0) {
        throw "Could not create the Python virtual environment."
    }
}

Write-Host "Installing Python dependencies..."
& $VenvPython -m pip install --disable-pip-version-check -r $RequirementsFile
if ($LASTEXITCODE -ne 0) {
    throw "Python dependency installation failed."
}

Write-Host "Installing client dependencies from the lockfile..."
Push-Location $ClientRoot
try {
    & npm.cmd ci
    if ($LASTEXITCODE -ne 0) {
        throw "Client dependency installation failed."
    }
} finally {
    Pop-Location
}

Write-Host ""
Write-Host "Installation complete. Start Ultron with:"
Write-Host "  .\app\scripts\start-app.ps1"
Write-Host "Then open http://localhost:4321/ultron"
