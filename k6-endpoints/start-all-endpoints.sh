#!/bin/bash

# Master script to start all k6 endpoint applications
# This script will start all triggerApp.sh scripts in subdirectories

set -e

echo "🚀 Starting all k6 endpoint applications..."
echo "============================================"

# Check if MONGO_URI is provided as argument or environment variable
if [ -z "$1" ] && [ -z "$MONGO_URI" ]; then
    echo "❌ Error: MONGO_URI is required!"
    echo ""
    echo "Usage:"
    echo "  $0 <MONGO_URI>"
    echo "  or"
    echo "  export MONGO_URI='<connection_string>' && $0"
    echo ""
    echo "Examples:"
    echo "  # For Atlas:"
    echo "  $0 'mongodb+srv://user:pass@cluster.mongodb.net/hrms?retryWrites=true&w=majority'"
    echo ""
    echo "  # For DocumentDB:"
    echo "  $0 'mongodb://user:pass@docdb-cluster.cluster-xyz.us-east-1.docdb.amazonaws.com:27017/hrms?ssl=true&replicaSet=rs0'"
    exit 1
fi

# Use argument if provided, otherwise use environment variable
if [ -n "$1" ]; then
    MONGO_URI="$1"
fi

echo "📍 Using MONGO_URI: ${MONGO_URI:0:50}..."
echo ""

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Array to store the endpoints and their directories
declare -a ENDPOINTS=()

# Find all directories containing triggerApp.sh
echo "🔍 Scanning for endpoint directories..."
for dir in "$SCRIPT_DIR"/*; do
    if [ -d "$dir" ] && [ -f "$dir/triggerApp.sh" ]; then
        endpoint_name=$(basename "$dir")
        ENDPOINTS+=("$endpoint_name")
        echo "  ✓ Found: $endpoint_name"
    fi
done

if [ ${#ENDPOINTS[@]} -eq 0 ]; then
    echo "❌ No endpoint directories found with triggerApp.sh files!"
    exit 1
fi

echo ""
echo "📋 Starting ${#ENDPOINTS[@]} endpoint(s):"

# Export MONGO_URI for all child processes
export MONGO_URI

# Start each endpoint
for endpoint in "${ENDPOINTS[@]}"; do
    echo ""
    echo "🔄 Starting $endpoint..."
    
    # Change to endpoint directory
    cd "$SCRIPT_DIR/$endpoint"
    
    # Check if app.js exists
    if [ ! -f "app.js" ]; then
        echo "  ⚠️  Warning: app.js not found in $endpoint directory, skipping..."
        continue
    fi
    
    # Make triggerApp.sh executable
    chmod +x triggerApp.sh
    
    # Execute the triggerApp.sh script
    if ./triggerApp.sh; then
        echo "  ✅ $endpoint started successfully"
    else
        echo "  ❌ Failed to start $endpoint"
    fi
done

# Return to original directory
cd "$SCRIPT_DIR"

echo ""
echo "🎯 Startup process completed!"
echo ""
echo "📊 PM2 Process Status:"
pm2 status

echo ""
echo "💡 Useful PM2 commands:"
echo "  pm2 status           - Show all processes"
echo "  pm2 logs             - Show all logs"
echo "  pm2 logs <app_name>  - Show logs for specific app"
echo "  pm2 restart all      - Restart all processes"
echo "  pm2 stop all         - Stop all processes"
echo "  pm2 delete all       - Delete all processes"
echo ""
echo "🎊 All endpoints are now running!"