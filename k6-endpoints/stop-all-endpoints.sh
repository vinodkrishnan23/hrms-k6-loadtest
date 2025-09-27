#!/bin/bash

# Script to stop all k6 endpoint applications
# This script will stop all PM2 processes for the endpoints

set -e

echo "🛑 Stopping all k6 endpoint applications..."
echo "==========================================="

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Array to store the endpoint names based on directory structure
declare -a ENDPOINTS=()

# Find all directories containing triggerApp.sh to get endpoint names
echo "🔍 Scanning for endpoint directories..."
for dir in "$SCRIPT_DIR"/*; do
    if [ -d "$dir" ] && [ -f "$dir/triggerApp.sh" ]; then
        endpoint_name=$(basename "$dir")
        ENDPOINTS+=("$endpoint_name")
        echo "  ✓ Found: $endpoint_name"
    fi
done

if [ ${#ENDPOINTS[@]} -eq 0 ]; then
    echo "❌ No endpoint directories found!"
    exit 1
fi

echo ""
echo "📋 Stopping ${#ENDPOINTS[@]} endpoint(s):"

# Stop each endpoint by PM2 process name
for endpoint in "${ENDPOINTS[@]}"; do
    echo ""
    echo "🔄 Stopping $endpoint..."
    
    # Determine PM2 process name based on endpoint
    case "$endpoint" in
        "attendance")
            pm2_name="attendance_crud"
            ;;
        "employee")
            pm2_name="employees_crud"
            ;;
        "profiles_large")
            pm2_name="profiles_crud"
            ;;
        *)
            # Default naming pattern: endpoint_crud
            pm2_name="${endpoint}_crud"
            ;;
    esac
    
    # Stop and delete the PM2 process
    if pm2 describe "$pm2_name" >/dev/null 2>&1; then
        echo "  🔄 Stopping PM2 process: $pm2_name"
        pm2 stop "$pm2_name"
        pm2 delete "$pm2_name"
        echo "  ✅ $endpoint stopped successfully"
    else
        echo "  ⚠️  PM2 process '$pm2_name' not found or already stopped"
    fi
done

echo ""
echo "💾 Saving PM2 configuration..."
pm2 save

echo ""
echo "📊 PM2 Process Status:"
pm2 status

echo ""
echo "🎊 All endpoints have been stopped!"
echo ""
echo "💡 To start all endpoints again, run:"
echo "  ./start-all-endpoints.sh '<MONGO_URI>'"