# Quick Start Scripts

This directory contains PowerShell scripts for quickly starting and stopping all services in the Radware Agentic AI application.

## Scripts

### `start_all.ps1`
Starts all backend services and the React frontend in one command.

**Usage:**
```powershell
.\start_all.ps1
```

**What it does:**
1. Starts MCP Server (port 5050)
2. Starts MCP Client (port 5000)
3. Starts A2A Server (port 7000)
4. Starts Email Agent (port 6001)
5. Starts Drive Agent (port 6002)
6. Starts React App (port 3000)
7. Verifies all services are running
8. Opens the application in your browser

Each service runs in its own PowerShell window, making it easy to monitor logs and debug issues.

### `stop_all.ps1`
Stops all running services.

**Usage:**
```powershell
.\stop_all.ps1
```

**What it does:**
1. Stops all Node.js processes (React app)
2. Stops all Python processes (backend services)
3. Verifies all ports are released

## Benefits

- **Time Saving**: Start all 6 services with one command instead of 6 separate terminal windows
- **Reliability**: Automatic verification that all services started successfully
- **Convenience**: Automatically opens the app in your browser
- **Clean Shutdown**: Easy way to stop all services at once

## Requirements

- Windows PowerShell 5.1 or higher
- Python 3.13+ installed at `C:/Program Files/Python313/python.exe`
- Node.js and npm installed
- All dependencies installed (see main README.md)

## Troubleshooting

If a service fails to start:
1. Check the individual service window for error messages
2. Verify all prerequisites are met (API keys, credentials, etc.)
3. Ensure all Python dependencies are installed
4. Check that ports are not already in use

If services don't stop cleanly:
1. Manually close the PowerShell windows
2. Use Task Manager to force-close remaining python.exe or node.exe processes
3. Check ports with: `netstat -ano | Select-String "5050|5000|7000|6001|6002|3000"`
