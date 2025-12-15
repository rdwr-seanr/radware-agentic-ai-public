# Radware Agentic AI - Stop All Services
# This script stops all backend services and the React frontend

Write-Host "===============================================" -ForegroundColor Cyan
Write-Host "  Radware Agentic AI - Stopping All Services" -ForegroundColor Cyan
Write-Host "===============================================" -ForegroundColor Cyan
Write-Host ""

# Stop Node processes (React)
Write-Host "Stopping React App..." -ForegroundColor Yellow
$nodeProcesses = Get-Process node -ErrorAction SilentlyContinue
if ($nodeProcesses) {
    $nodeProcesses | Stop-Process -Force
    Write-Host "Stopped React App" -ForegroundColor Green
} else {
    Write-Host "  No React processes found" -ForegroundColor Gray
}

# Stop Python processes (Backend services)
Write-Host "Stopping Backend Services..." -ForegroundColor Yellow

$pythonProcesses = Get-Process python -ErrorAction SilentlyContinue
if ($pythonProcesses) {
    $count = $pythonProcesses.Count
    $pythonProcesses | Stop-Process -Force
    Write-Host "Stopped $count Python processes" -ForegroundColor Green
} else {
    Write-Host "  No Python processes found" -ForegroundColor Gray
}

Write-Host ""
Write-Host "Verifying services are stopped..." -ForegroundColor Yellow
Start-Sleep -Seconds 2

$ports = @(5050, 5000, 7000, 6001, 6002, 3000)
$anyRunning = $false

foreach ($port in $ports) {
    $listening = netstat -ano | Select-String ":$port" | Select-String "LISTENING"
    if ($listening) {
        Write-Host "Warning: Port $port still in use" -ForegroundColor Red
        $anyRunning = $true
    }
}

if (-not $anyRunning) {
    Write-Host "All services stopped successfully" -ForegroundColor Green
}

Write-Host ""
Write-Host "===============================================" -ForegroundColor Cyan
Write-Host "  Done!" -ForegroundColor Cyan
Write-Host "===============================================" -ForegroundColor Cyan
Write-Host ""
