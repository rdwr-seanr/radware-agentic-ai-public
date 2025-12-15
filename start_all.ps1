# Radware Agentic AI - Start All Services
# This script starts all backend services and the React frontend

Write-Host "===============================================" -ForegroundColor Cyan
Write-Host "  Radware Agentic AI - Starting All Services" -ForegroundColor Cyan
Write-Host "===============================================" -ForegroundColor Cyan
Write-Host ""

$ProjectRoot = "c:\Users\SeanR\Documents\radware-agentic-ai"
$PythonExe = "C:/Program Files/Python313/python.exe"

# Set environment variable for all processes
$env:PYTHONPATH = $ProjectRoot

# Function to start a service in a new window
function Start-Service {
    param(
        [string]$Name,
        [string]$WorkingDir,
        [string]$Command,
        [int]$Port
    )
    
    Write-Host "Starting $Name on port $Port..." -ForegroundColor Yellow
    
    $scriptBlock = @"
cd '$WorkingDir'
`$env:PYTHONPATH='$ProjectRoot'
Write-Host '$Name is starting...' -ForegroundColor Green
& $Command
"@
    
    Start-Process powershell -ArgumentList "-NoExit", "-Command", $scriptBlock
    Start-Sleep -Milliseconds 500
}

# Start Backend Services
Write-Host "Starting Backend Services..." -ForegroundColor Green
Write-Host ""

Start-Service -Name "MCP Server" -WorkingDir $ProjectRoot -Command "'$PythonExe' -m mcp_server.mcp_server" -Port 5050
Start-Sleep -Seconds 2

Start-Service -Name "MCP Client" -WorkingDir $ProjectRoot -Command "'$PythonExe' -m mcp_client.mcp_client" -Port 5000
Start-Sleep -Seconds 1

Start-Service -Name "A2A Server" -WorkingDir $ProjectRoot -Command "'$PythonExe' -m A2A_server.A2A_server" -Port 7000
Start-Sleep -Seconds 1

Start-Service -Name "Email Agent" -WorkingDir $ProjectRoot -Command "'$PythonExe' -m A2A_client.email_agent.A2A_client_email_agent" -Port 6001
Start-Sleep -Seconds 1

Start-Service -Name "Drive Agent" -WorkingDir $ProjectRoot -Command "'$PythonExe' -m A2A_client.drive_agent.A2A_client_drive_agent" -Port 6002
Start-Sleep -Seconds 2

# Start React Frontend
Write-Host "Starting React Frontend..." -ForegroundColor Green
$reactDir = Join-Path $ProjectRoot "my-react-app"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$reactDir'; Write-Host 'React App is starting...' -ForegroundColor Green; npm start"

Write-Host ""
Write-Host "Waiting for services to initialize..." -ForegroundColor Yellow
Start-Sleep -Seconds 8

# Verify all services are running
Write-Host ""
Write-Host "Verifying Services..." -ForegroundColor Green
Write-Host ""

$ports = @(5050, 5000, 7000, 6001, 6002, 3000)
$services = @("MCP Server", "MCP Client", "A2A Server", "Email Agent", "Drive Agent", "React App")

for ($i = 0; $i -lt $ports.Length; $i++) {
    $port = $ports[$i]
    $service = $services[$i]
    
    $listening = netstat -ano | Select-String ":$port" | Select-String "LISTENING"
    
    if ($listening) {
        Write-Host "[OK] $service (port $port)" -ForegroundColor Green
    } else {
        Write-Host "[FAIL] $service (port $port) - NOT RUNNING" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "===============================================" -ForegroundColor Cyan
Write-Host "  All services started!" -ForegroundColor Cyan
Write-Host "===============================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Opening application in browser..." -ForegroundColor Yellow
Start-Sleep -Seconds 2
Start-Process "http://localhost:3000"
Write-Host ""
Write-Host "Application is ready at: http://localhost:3000" -ForegroundColor Green
Write-Host ""
Write-Host "Press any key to exit this script (services will keep running)..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
