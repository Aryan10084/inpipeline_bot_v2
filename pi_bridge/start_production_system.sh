#!/bin/bash
# Production System Startup Script for Raspberry Pi 5
# Starts all components for Pipeline Inspection Robot

set -e

echo "🚀 Starting Pipeline Inspection Robot Production System"
echo "=================================================="

# Configuration
ROS2_WS_PATH="$HOME/pi_bridge/ros2_ws"
BRIDGE_PATH="$HOME/pi_bridge"
LOG_PATH="/tmp/pipeline_robot_logs"

# Create log directory
mkdir -p $LOG_PATH

# Function to check if process is running
check_process() {
    if pgrep -f "$1" > /dev/null; then
        echo "✅ $1 is running"
        return 0
    else
        echo "❌ $1 is not running"
        return 1
    fi
}

# Function to start process with logging
start_process() {
    local name=$1
    local command=$2
    local log_file="$LOG_PATH/${name}.log"
    
    echo "🔄 Starting $name..."
    nohup $command > $log_file 2>&1 &
    sleep 2
    
    if check_process "$name"; then
        echo "✅ $name started successfully"
    else
        echo "❌ Failed to start $name"
        echo "Check log: $log_file"
        exit 1
    fi
}

# Check if ROS2 is installed
if ! command -v ros2 &> /dev/null; then
    echo "❌ ROS2 not found. Please install ROS2 Jazzy first."
    exit 1
fi

# Source ROS2
echo "🔄 Sourcing ROS2 environment..."
source /opt/ros/jazzy/setup.bash

# Build ROS2 workspace if needed
if [ -d "$ROS2_WS_PATH" ]; then
    echo "🔄 Building ROS2 workspace..."
    cd $ROS2_WS_PATH
    colcon build --packages-select pi_bridge
    source install/setup.bash
    echo "✅ ROS2 workspace built"
else
    echo "❌ ROS2 workspace not found at $ROS2_WS_PATH"
    exit 1
fi

# Check if Teensy is connected
if [ ! -e "/dev/ttyACM0" ]; then
    echo "⚠️  Warning: Teensy not detected at /dev/ttyACM0"
    echo "   Make sure Teensy 4.1 is connected and running micro-ROS firmware"
fi

# Start micro-ROS agent for Teensy communication
echo "🔄 Starting micro-ROS agent..."
start_process "micro_ros_agent" "ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyACM0"

# Start ROS2 nodes
echo "🔄 Starting ROS2 nodes..."

# Hardware Interface Node
start_process "hardware_interface_node" "ros2 run pi_bridge hardware_interface_node"

# Video Stream Node
start_process "video_stream_node" "ros2 run pi_bridge video_stream_node"

# Telemetry Node
start_process "telemetry_node" "ros2 run pi_bridge telemetry_node"

# API Bridge Node
start_process "api_bridge_node" "ros2 run pi_bridge api_bridge_node"

# Start FastAPI server
echo "🔄 Starting FastAPI server..."
cd $BRIDGE_PATH
start_process "api_server" "python3 api_server.py"

# Start WebSocket server
echo "🔄 Starting WebSocket server..."
start_process "websocket_server" "python3 websocket_server.py"

# Wait a moment for everything to initialize
sleep 5

echo ""
echo "🎉 Production System Started Successfully!"
echo "=================================================="
echo "📊 System Status:"

# Check all processes
check_process "micro_ros_agent"
check_process "hardware_interface_node"
check_process "video_stream_node"
check_process "telemetry_node"
check_process "api_bridge_node"
check_process "api_server"
check_process "websocket_server"

echo ""
echo "🌐 Network Endpoints:"
echo "   REST API: http://$(hostname -I | awk '{print $1}'):8000"
echo "   WebSocket: ws://$(hostname -I | awk '{print $1}'):8001"
echo "   Health Check: http://$(hostname -I | awk '{print $1}'):8000/health"

echo ""
echo "📋 Useful Commands:"
echo "   View logs: tail -f $LOG_PATH/*.log"
echo "   Stop system: $BRIDGE_PATH/stop_production_system.sh"
echo "   Check ROS2 topics: ros2 topic list"
echo "   Monitor telemetry: ros2 topic echo /telemetry_combined"

echo ""
echo "✅ System is ready for laptop connection!"
echo "   Configure laptop GUI to connect to: $(hostname -I | awk '{print $1}')"