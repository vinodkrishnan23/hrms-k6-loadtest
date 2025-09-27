# k6 Endpoints Management Scripts

This directory contains management scripts to easily start, stop, and monitor all k6 endpoint applications.

## Scripts Overview

### 🚀 `start-all-endpoints.sh`
Starts all endpoint applications using PM2.

**Usage:**
```bash
# Method 1: Pass MONGO_URI as argument
./start-all-endpoints.sh "mongodb+srv://user:pass@cluster.mongodb.net/hrms"

# Method 2: Export MONGO_URI environment variable
export MONGO_URI="mongodb+srv://user:pass@cluster.mongodb.net/hrms"
./start-all-endpoints.sh
```

**What it does:**
- Scans for all directories containing `triggerApp.sh`
- Sets the MONGO_URI environment variable
- Executes each `triggerApp.sh` script
- Shows PM2 status after completion

### 🛑 `stop-all-endpoints.sh`
Stops all endpoint applications by stopping their PM2 processes.

**Usage:**
```bash
./stop-all-endpoints.sh
```

**What it does:**
- Identifies all endpoint PM2 processes
- Stops and deletes each PM2 process
- Saves PM2 configuration
- Shows final PM2 status

### 📊 `status-all-endpoints.sh`
Shows the status of all endpoint applications.

**Usage:**
```bash
./status-all-endpoints.sh
```

**What it does:**
- Lists all detected endpoints
- Shows individual endpoint status (running/stopped/error)
- Displays CPU and memory usage
- Shows complete PM2 status table

## Directory Structure

```
k6-endpoints/
├── start-all-endpoints.sh     # Start all endpoints
├── stop-all-endpoints.sh      # Stop all endpoints  
├── status-all-endpoints.sh    # Check status of all endpoints
├── README.md                  # This file
├── attendance/
│   ├── app.js
│   └── triggerApp.sh
├── employee/
│   ├── app.js
│   └── triggerApp.sh
└── profiles_large/
    ├── app.js
    └── triggerApp.sh
```

## Endpoint to PM2 Process Mapping

| Directory | PM2 Process Name |
|-----------|------------------|
| attendance | attendance_crud |
| employee | employees_crud |
| profiles_large | profiles_crud |

## Connection String Examples

### MongoDB Atlas
```bash
./start-all-endpoints.sh "mongodb+srv://username:password@cluster.mongodb.net/database?retryWrites=true&w=majority"
```

### Amazon DocumentDB
```bash
./start-all-endpoints.sh "mongodb://username:password@docdb-cluster.cluster-xyz.us-east-1.docdb.amazonaws.com:27017/database?ssl=true&replicaSet=rs0"
```

## Common PM2 Commands

```bash
# View all processes
pm2 status

# View logs for all processes
pm2 logs

# View logs for specific process
pm2 logs attendance_crud

# Restart all processes
pm2 restart all

# Monitor processes in real-time
pm2 monit

# Stop all processes
pm2 stop all

# Delete all processes
pm2 delete all
```

## Troubleshooting

### Issue: Script permission denied
**Solution:**
```bash
chmod +x *.sh
```

### Issue: PM2 not found
**Solution:**
```bash
npm install -g pm2
```

### Issue: Port already in use
**Solution:**
```bash
./stop-all-endpoints.sh
# Wait a few seconds
./start-all-endpoints.sh "<MONGO_URI>"
```

### Issue: Memory issues
The scripts are configured with appropriate memory limits:
- attendance: 8GB max heap
- employee: 16GB max heap  
- profiles_large: 8GB max heap

## Quick Start

1. **Start all endpoints:**
   ```bash
   ./start-all-endpoints.sh "your-mongo-connection-string"
   ```

2. **Check status:**
   ```bash
   ./status-all-endpoints.sh
   ```

3. **Stop all endpoints:**
   ```bash
   ./stop-all-endpoints.sh
   ```

## Notes

- All scripts automatically detect available endpoints by scanning for directories with `triggerApp.sh` files
- The MONGO_URI is shared across all endpoints
- PM2 processes are automatically saved and configured for startup
- Scripts include comprehensive error handling and status reporting