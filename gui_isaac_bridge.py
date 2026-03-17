"""
GUI to Isaac Sim Bridge
Connects your GUI joint sliders to Isaac Sim robot
"""

import socket
import json
import threading
import time
from typing import Dict

class GUIIsaacBridge:
    def __init__(self, port=8765):
        self.port = port
        self.server_socket = None
        self.client_socket = None
        self.running = False
        self.server_thread = None
        
        # Joint positions from GUI
        self.joint_positions = {}
        
        # Callbacks for GUI updates
        self.gui_callbacks = []
    
    def start_server(self):
        """Start TCP server to receive commands from GUI"""
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind(('localhost', self.port))
            self.server_socket.listen(1)
            
            print(f"✅ GUI-Isaac bridge server started on port {self.port}")
            
            self.running = True
            self.server_thread = threading.Thread(target=self._server_loop, daemon=True)
            self.server_thread.start()
            
            return True
            
        except Exception as e:
            print(f"❌ Failed to start server: {e}")
            return False
    
    def _server_loop(self):
        """Main server loop"""
        while self.running:
            try:
                print("Waiting for GUI connection...")
                self.client_socket, addr = self.server_socket.accept()
                print(f"✅ GUI connected from {addr}")
                
                # Handle client
                self._handle_client()
                
            except Exception as e:
                if self.running:
                    print(f"Server error: {e}")
                time.sleep(1)
    
    def _handle_client(self):
        """Handle GUI client connection"""
        try:
            while self.running and self.client_socket:
                # Receive data from GUI
                data = self.client_socket.recv(1024)
                if not data:
                    break
                
                # Parse command
                try:
                    command = json.loads(data.decode())
                    self._process_command(command)
                except json.JSONDecodeError:
                    print(f"Invalid JSON received: {data}")
                
        except Exception as e:
            print(f"Client handling error: {e}")
        finally:
            if self.client_socket:
                self.client_socket.close()
                self.client_socket = None
            print("GUI disconnected")
    
    def _process_command(self, command):
        """Process command from GUI"""
        try:
            cmd_type = command.get('type')
            
            if cmd_type == 'joint_position':
                joint_name = command.get('joint')
                position_rad = command.get('position')
                
                if joint_name and position_rad is not None:
                    # Convert radians to degrees for Isaac Sim
                    angle_deg = position_rad * 57.2958
                    
                    # Store position
                    self.joint_positions[joint_name] = angle_deg
                    
                    # Send to Isaac Sim controller
                    self._send_to_isaac(joint_name, angle_deg)
                    
                    print(f"GUI → Isaac: {joint_name} = {angle_deg:.1f}°")
            
            elif cmd_type == 'multiple_joints':
                joint_positions = command.get('positions', {})
                
                for joint_name, position_rad in joint_positions.items():
                    angle_deg = position_rad * 57.2958
                    self.joint_positions[joint_name] = angle_deg
                    self._send_to_isaac(joint_name, angle_deg)
                
                print(f"GUI → Isaac: {len(joint_positions)} joints updated")
            
        except Exception as e:
            print(f"Command processing error: {e}")
    
    def _send_to_isaac(self, joint_name, angle_degrees):
        """Send joint command to Isaac Sim"""
        # This will be called by Isaac Sim script
        # For now, just store the command
        pass
    
    def get_joint_command(self, joint_name):
        """Get latest joint command for Isaac Sim"""
        return self.joint_positions.get(joint_name, 0.0)
    
    def get_all_joint_commands(self):
        """Get all joint commands"""
        return self.joint_positions.copy()
    
    def stop(self):
        """Stop the bridge server"""
        self.running = False
        
        if self.client_socket:
            self.client_socket.close()
        
        if self.server_socket:
            self.server_socket.close()
        
        print("GUI-Isaac bridge stopped")

# Global bridge instance
_bridge = None

def get_bridge():
    """Get singleton bridge instance"""
    global _bridge
    if _bridge is None:
        _bridge = GUIIsaacBridge()
        _bridge.start_server()
    return _bridge

def send_joint_to_isaac(joint_name, position_radians):
    """Send joint command from GUI to Isaac Sim"""
    try:
        import socket
        import json
        
        # Create socket connection
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect(('localhost', 8765))
        
        # Send command
        command = {
            'type': 'joint_position',
            'joint': joint_name,
            'position': position_radians
        }
        
        sock.send(json.dumps(command).encode())
        sock.close()
        
        return True
        
    except Exception as e:
        print(f"Failed to send to Isaac: {e}")
        return False

if __name__ == "__main__":
    # Test the bridge
    bridge = get_bridge()
    
    try:
        print("Bridge running... Press Ctrl+C to stop")
        while True:
            time.sleep(1)
            
            # Show current joint positions
            positions = bridge.get_all_joint_commands()
            if positions:
                print(f"Current positions: {positions}")
            
    except KeyboardInterrupt:
        print("\nStopping bridge...")
        bridge.stop()