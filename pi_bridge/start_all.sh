#!/bin/bash
# Start all Pi Bridge services

echo "Starting Pipeline Robot Pi Bridge..."

# Source ROS2
source /opt/ros/jazzy/setup.bash
source ~/pi_bridge/ros2_ws/install/setup.bash

# Start micro-ROS agent in background
echo "Starting micro-ROS agent..."
ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyACM0 &
MICROROS_PID=$!

# Wait for micro-ROS to initialize
sleep 2

# Start ROS2 nodes in background
echo "Starting ROS2 nodes..."
ros2 run pi_bridge hardware_interface_node &
ros2 run pi_bridge telemetry_node &
ros2 run pi_bridge control_node &
ros2 run pi_bridge video_stream_node &
ros2 run pi_bridge bridge_node &

# Wait for ROS2 nodes to initialize
sleep 3

# Start API server (foreground)
echo "Starting API server..."
cd ~/pi_bridge
python3 api_server.py

# Cleanup on exit
trap "kill $MICROROS_PID; killall ros2; exit" INT TERM
