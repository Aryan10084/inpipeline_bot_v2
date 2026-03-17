"""
Isaac Sim GUI Listener
Receives commands from GUI and moves robot
Copy and paste this into Isaac Sim Script Editor AFTER the controller script
"""

import socket
import json
import threading
import time

class IsaacGUIListener:
    def __init__(self, controller):
        self.controller = controller
        self.running = False
        self.listener_thread = None
        
    def start_listening(self, port=8765):
        """Start listening for GUI commands"""
        try:
            self.running = True
            self.listener_thread = threading.Thread(target=self._listen_loop, args=(port,), daemon=True)
            self.listener_thread.start()
            
            print(f"✅ Isaac Sim listening for GUI on port {port}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to start listener: {e}")
            return False
    
    def _listen_loop(self, port):
        """Main listening loop"""
        server_socket = None
        
        try:
            server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server_socket.bind(('localhost', port))
            server_socket.listen(1)
            
            print("Waiting for GUI connection...")
            
            while self.running:
                try:
                    client_socket, addr = server_socket.accept()
                    print(f"✅ GUI connected from {addr}")
                    
                    # Handle GUI commands
                    while self.running:
                        data = client_socket.recv(1024)
                        if not data:
                            break
                        
                        try:
                            command = json.loads(data.decode())
                            self._process_gui_command(command)
                        except json.JSONDecodeError:
                            print(f"Invalid command: {data}")
                    
                    client_socket.close()
                    print("GUI disconnected")
                    
                except socket.timeout:
                    continue
                except Exception as e:
                    if self.running:
                        print(f"Connection error: {e}")
                    time.sleep(1)
                    
        except Exception as e:
            print(f"Listener error: {e}")
        finally:
            if server_socket:
                server_socket.close()
    
    def _process_gui_command(self, command):
        """Process command from GUI"""
        try:
            cmd_type = command.get('type')
            
            if cmd_type == 'joint_position':
                joint_name = command.get('joint')
                position_rad = command.get('position')
                
                if joint_name and position_rad is not None:
                    # Convert radians to degrees
                    angle_deg = position_rad * 57.2958
                    
                    # Send to robot controller
                    success = self.controller.set_joint_rotation(joint_name, angle_deg)
                    
                    if success:
                        print(f"GUI → Robot: {joint_name} = {angle_deg:.1f}°")
                    else:
                        print(f"Failed to set {joint_name}")
            
            elif cmd_type == 'multiple_joints':
                joint_positions = command.get('positions', {})
                
                for joint_name, position_rad in joint_positions.items():
                    angle_deg = position_rad * 57.2958
                    self.controller.set_joint_rotation(joint_name, angle_deg)
                
                print(f"GUI → Robot: Updated {len(joint_positions)} joints")
            
        except Exception as e:
            print(f"Command processing error: {e}")
    
    def stop(self):
        """Stop listening"""
        self.running = False
        print("Stopped listening for GUI commands")

# Create listener (assumes 'controller' exists from previous script)
if 'controller' in globals():
    listener = IsaacGUIListener(controller)
    listener.start_listening()
    
    print("\n🎉 Isaac Sim is now listening for GUI commands!")
    print("Next: Run your GUI and test the connection")
else:
    print("❌ Controller not found. Run the controller script first!")