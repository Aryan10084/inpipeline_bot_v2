#!/bin/bash
# Stop Production System Script for Raspberry Pi 5

echo "🛑 Stopping Pipeline Inspection Robot Production System"
echo "======================================================"

# Function to stop process
stop_process() {
    local name=$1
    echo "🔄 Stopping $name..."
    
    if pgrep -f "$name" > /dev/null; then
        pkill -f "$name"
        sleep 2
        
        if pgrep -f "$name" > /dev/null; then
            echo "⚠️  Force killing $name..."
            pkill -9 -f "$name"
        fi
        
        echo "✅ $name stopped"
    else
        echo "ℹ️  $name was not running"
    fi
}

# Stop all processes
stop_process "websocket_server"
stop_process "api_server"
stop_process "api_bridge_node"
stop_process "telemetry_node"
stop_process "video_stream_node"
stop_process "hardware_interface_node"
stop_process "micro_ros_agent"

echo ""
echo "✅ Production System Stopped"
echo "📋 Log files preserved in /tmp/pipeline_robot_logs/"