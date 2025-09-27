#!/bin/bash

# Script to check status of all k6 endpoint applications
# This script will show the status of all PM2 processes for the endpoints

set -e

echo "📊 k6 Endpoint Applications Status"
echo "=================================="

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Array to store the endpoint names and their PM2 process names
declare -a ENDPOINTS=()
declare -A PM2_NAMES

# Find all directories containing triggerApp.sh to get endpoint names
echo "🔍 Detected endpoint directories:"
for dir in "$SCRIPT_DIR"/*; do
    if [ -d "$dir" ] && [ -f "$dir/triggerApp.sh" ]; then
        endpoint_name=$(basename "$dir")
        ENDPOINTS+=("$endpoint_name")
        
        # Determine PM2 process name based on endpoint
        case "$endpoint_name" in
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
                pm2_name="${endpoint_name}_crud"
                ;;
        esac
        
        PM2_NAMES["$endpoint_name"]="$pm2_name"
        echo "  📁 $endpoint_name → PM2: $pm2_name"
    fi
done

if [ ${#ENDPOINTS[@]} -eq 0 ]; then
    echo "❌ No endpoint directories found!"
    exit 1
fi

echo ""
echo "🎯 Individual Endpoint Status:"
echo "------------------------------"

all_running=true

for endpoint in "${ENDPOINTS[@]}"; do
    pm2_name="${PM2_NAMES[$endpoint]}"
    
    if pm2 describe "$pm2_name" >/dev/null 2>&1; then
        status=$(pm2 jlist | jq -r ".[] | select(.name == \"$pm2_name\") | .pm2_env.status" 2>/dev/null || echo "unknown")
        memory=$(pm2 jlist | jq -r ".[] | select(.name == \"$pm2_name\") | .monit.memory" 2>/dev/null || echo "0")
        cpu=$(pm2 jlist | jq -r ".[] | select(.name == \"$pm2_name\") | .monit.cpu" 2>/dev/null || echo "0")
        
        # Convert memory to MB
        if [[ "$memory" =~ ^[0-9]+$ ]]; then
            memory_mb=$((memory / 1024 / 1024))
            memory_str="${memory_mb}MB"
        else
            memory_str="N/A"
        fi
        
        case "$status" in
            "online")
                echo "  ✅ $endpoint: RUNNING (CPU: ${cpu}%, Memory: ${memory_str})"
                ;;
            "stopped")
                echo "  🔴 $endpoint: STOPPED"
                all_running=false
                ;;
            "errored")
                echo "  ❌ $endpoint: ERROR"
                all_running=false
                ;;
            *)
                echo "  ⚠️  $endpoint: $status"
                all_running=false
                ;;
        esac
    else
        echo "  ❌ $endpoint: NOT FOUND"
        all_running=false
    fi
done

echo ""
echo "📈 Complete PM2 Status:"
echo "-----------------------"
pm2 status

echo ""
if [ "$all_running" = true ]; then
    echo "🎊 All endpoints are running successfully!"
else
    echo "⚠️  Some endpoints are not running properly."
    echo ""
    echo "💡 To start all endpoints:"
    echo "  ./start-all-endpoints.sh '<MONGO_URI>'"
    echo ""
    echo "💡 To stop all endpoints:"
    echo "  ./stop-all-endpoints.sh"
fi

echo ""
echo "📋 Quick Commands:"
echo "  pm2 logs             - Show all logs"
echo "  pm2 logs <app_name>  - Show logs for specific app"
echo "  pm2 restart all      - Restart all processes"
echo "  pm2 monit           - Monitor processes in real-time"