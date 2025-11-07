# Windows Terminal Scripts

This directory contains Windows batch files for starting and stopping the backend and frontend servers using Windows terminals instead of VS Code's integrated terminal.

## Available Scripts

### 🚀 Starting Servers

1. **`start_all.bat`** - Starts both backend and frontend in separate terminal windows
2. **`backend/start_backend.bat`** - Starts only the backend server
3. **`frontend/start_frontend.bat`** - Starts only the frontend server

### 🛑 Stopping Servers

1. **`stop_servers.bat`** - Stops all running backend and frontend processes

## VS Code Tasks

The following tasks are available in VS Code (Ctrl+Shift+P → "Tasks: Run Task"):

- **Start Backend** - Run backend server in VS Code terminal
- **Start Frontend** - Run frontend server in VS Code terminal
- **Start All Servers** - Launch both servers in separate windows
- **Stop All Servers** - Kill all running server processes
- **Setup Backend Environment** - Create Python virtual environment
- **Install Backend Dependencies** - Install Python packages
- **Install Frontend Dependencies** - Install Node.js packages

## Usage Instructions

### Option 1: Double-click batch files
- Double-click `start_all.bat` to start both servers
- Double-click `stop_servers.bat` to stop all servers

### Option 2: Use VS Code Command Palette
1. Press `Ctrl+Shift+P`
2. Type "Tasks: Run Task"
3. Select the desired task

### Option 3: Use VS Code Terminal
```bash
# Start all servers
start_all.bat

# Stop all servers
stop_servers.bat
```

## Benefits of Using Windows Terminals

- **Stability**: Prevents random server shutdowns that can occur with VS Code integrated terminals
- **Independence**: Servers run independently of VS Code
- **Visibility**: Each server runs in its own window for easy monitoring
- **Performance**: Reduced resource usage within VS Code

## Troubleshooting

### If servers won't start:
1. Make sure Python and Node.js are installed
2. Run the setup tasks first:
   - "Setup Backend Environment"
   - "Install Backend Dependencies" 
   - "Install Frontend Dependencies"

### If ports are already in use:
1. Run `stop_servers.bat` to free up ports 3000 and 5000
2. Then start the servers again

### If batch files don't work:
1. Right-click the batch file
2. Select "Run as administrator"
3. Check that your antivirus isn't blocking the files