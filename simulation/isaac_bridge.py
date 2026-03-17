"""
Isaac Sim integration bridge for Sony Pipeline Robot
Real-time simulation synchronization with GUI
"""

import asyncio
import threading
import time
from typing import Dict, Tuple, Optional
import numpy as np
import json
import websocket
from dataclasses import dataclass


@dataclass
class RobotState:
    """Robot state data structure"""
    position: Tuple[float, float, float] = (0.0, 0.0, 0.0)
    orientation: Tuple[float, float, float] = (0.0, 0.0, 0.0)
    joint_positions: Dict[str, float] = None
    wheel_velocities: Tuple[float, float] = (0.0, 0.0)
    
    def __post_init__(self):
        if self.joint_positions is None:
            self.joint_positions = {
                "pitch1_1": 0.0,
                "pitch2_1": 0.0, 
                "roll1": 0.0,
                "pitch1_2": 0.0,
                "pitch2_2": 0.0,
                "roll2": 0.0,
                "roll3": 0.0
            }


class IsaacSimBridge:
    """Bridge for Isaac Sim digital twin synchronization"""
    
    def __init__(self):
        self.connected = False
        self.isaac_available = False
        self.robot_state = RobotState()
        self.simulation_thread = None
        self.running = False
        self.ws_server = None
        self.gui_callbacks = []
        
        # Try to import Isaac Sim 5.1.0 (works with ZIP installation)
        try:
            # Add Isaac Sim to Python path if needed
            self._setup_isaac_sim_path()
            
            import omni.isaac.core
            from omni.isaac.core import World
            from omni.isaac.core.utils.stage import add_reference_to_stage
            from omni.isaac.core.articulations import Articulation
            from omni.isaac.core.utils.prims import create_prim
            import omni.usd
            self.isaac_available = True
            print("Isaac Sim 5.1.0 available - digital twin enabled")
        except ImportError as e:
            print(f"Isaac Sim not available - running mock simulation: {e}")
            self.isaac_available = False
    
    def _setup_isaac_sim_path(self):
        """Setup Isaac Sim path for ZIP installations"""
        import sys
        import os
        import glob
        
        # Check if Isaac Sim is already in path
        try:
            import omni.isaac.core
            return  # Already available
        except ImportError:
            pass
        
        # Search for Isaac Sim ZIP installations
        search_patterns = [
            "C:/isaac-sim",        # Your exact path
            "C:/isaac-sim-*",
            "C:/isaac_sim_*", 
            "C:/IsaacSim-*",
            "C:/NVIDIA/isaac-sim-*",
        ]
        
        for pattern in search_patterns:
            try:
                matches = glob.glob(pattern)
                for match in matches:
                    if os.path.isdir(match):
                        # Add to Python path
                        if match not in sys.path:
                            sys.path.insert(0, match)
                        
                        # Try common subdirectories
                        subdirs = ["kit/python", "exts", "apps"]
                        for subdir in subdirs:
                            full_path = os.path.join(match, subdir)
                            if os.path.exists(full_path) and full_path not in sys.path:
                                sys.path.insert(0, full_path)
                        
                        print(f"Added Isaac Sim path: {match}")
                        return
            except:
                continue
    
    def connect(self, urdf_path: str = "sony urdf/sony urdf/urdf/sony_robot_fixed.urdf"):
        """Connect to Isaac Sim instance and load robot"""
        if not self.isaac_available:
            print("Isaac Sim not installed - starting mock simulation")
            self._start_mock_simulation()
            return True
        
        try:
            from omni.isaac.core import World
            from omni.isaac.core.utils.stage import add_reference_to_stage
            from omni.isaac.core.articulations import Articulation
            from omni.isaac.core.utils.prims import create_prim
            import omni.usd
            import os
            
            # Create world
            self.world = World(stage_units_in_meters=1.0)
            
            # Convert relative path to absolute
            if not os.path.isabs(urdf_path):
                urdf_path = os.path.abspath(urdf_path)
            
            # Load robot URDF
            robot_prim_path = "/World/sony_robot"
            
            # Import URDF (Isaac Sim 5.1.0 method)
            from omni.isaac.urdf import _urdf
            
            # Import URDF to stage
            _urdf.acquire_urdf_interface().parse_urdf(
                urdf_path=urdf_path,
                import_config=_urdf.ImportConfig(
                    merge_fixed_joints=False,
                    convex_decomp=False,
                    import_inertia_tensor=True,
                    fix_base=True,
                    make_default_prim=True,
                    create_physics_scene=True
                ),
                prim_path=robot_prim_path
            )
            
            # Create articulation
            self.robot = self.world.scene.add(
                Articulation(
                    prim_path=robot_prim_path,
                    name="sony_robot"
                )
            )
            
            # Initialize world
            self.world.reset()
            
            self.connected = True
            self._start_simulation_loop()
            print("Isaac Sim 5.1.0 connected successfully!")
            return True
            
        except Exception as e:
            print(f"Failed to connect to Isaac Sim: {e}")
            print("Starting mock simulation instead...")
            self._start_mock_simulation()
            return True
    
    def disconnect(self):
        """Disconnect from Isaac Sim"""
        self.running = False
        if self.simulation_thread:
            self.simulation_thread.join()
        
        if self.connected and self.isaac_available:
            try:
                self.world.stop()
                self.world.clear()
            except:
                pass
        
        self.connected = False
        print("Isaac Sim disconnected")
    
    def update_robot_pose(self, position: Tuple[float, float, float], 
                         orientation: Tuple[float, float, float]):
        """Update robot pose in simulation
        
        Args:
            position: (x, y, z) position in meters
            orientation: (roll, pitch, yaw) in degrees
        """
        if not self.connected:
            return
        
        self.robot_state.position = position
        self.robot_state.orientation = orientation
        
        if self.isaac_available:
            try:
                # Convert Euler to quaternion
                roll, pitch, yaw = np.radians(orientation)
                quat = self._euler_to_quaternion(roll, pitch, yaw)
                self.robot.set_world_pose(position, quat)
            except Exception as e:
                print(f"Error updating robot pose: {e}")
        
        self._notify_gui_update()
    
    def update_joint_states(self, joint_positions: Dict[str, float]):
        """Update robot joint states
        
        Args:
            joint_positions: Dictionary of joint names to positions (radians)
        """
        if not self.connected:
            return
        
        # Update internal state
        self.robot_state.joint_positions.update(joint_positions)
        
        if self.isaac_available:
            try:
                # Get joint indices and set positions
                joint_names = list(joint_positions.keys())
                joint_indices = []
                joint_values = []
                
                for name, position in joint_positions.items():
                    try:
                        idx = self.robot.get_dof_index(name)
                        joint_indices.append(idx)
                        joint_values.append(position)
                    except:
                        print(f"Joint {name} not found in robot")
                
                if joint_indices:
                    self.robot.set_joint_positions(np.array(joint_values), joint_indices)
                    
            except Exception as e:
                print(f"Error updating joint states: {e}")
        
        self._notify_gui_update()
    
    def update_wheel_velocities(self, left_vel: float, right_vel: float):
        """Update wheel velocities for differential drive
        
        Args:
            left_vel: Left wheel velocity (rad/s)
            right_vel: Right wheel velocity (rad/s)
        """
        if not self.connected:
            return
        
        self.robot_state.wheel_velocities = (left_vel, right_vel)
        
        if self.isaac_available:
            try:
                # Update wheel joint velocities
                wheel_joints = ["roll1", "roll2", "roll3"]  # Based on URDF
                velocities = [left_vel, right_vel, (left_vel + right_vel) / 2]
                
                for joint_name, vel in zip(wheel_joints, velocities):
                    try:
                        idx = self.robot.get_dof_index(joint_name)
                        self.robot.set_joint_velocity(vel, idx)
                    except:
                        pass
                        
            except Exception as e:
                print(f"Error updating wheel velocities: {e}")
        
        self._notify_gui_update()
    
    def get_simulation_state(self) -> Dict:
        """Get current simulation state
        
        Returns:
            Dictionary containing simulation state data
        """
        if not self.connected:
            return {}
        
        try:
            state = {
                "position": self.robot_state.position,
                "orientation": self.robot_state.orientation,
                "joint_positions": self.robot_state.joint_positions.copy(),
                "wheel_velocities": self.robot_state.wheel_velocities,
                "timestamp": time.time()
            }
            
            if self.isaac_available and hasattr(self, 'robot'):
                # Get actual state from Isaac Sim
                try:
                    pos, quat = self.robot.get_world_pose()
                    euler = self._quaternion_to_euler(quat)
                    state["position"] = tuple(pos)
                    state["orientation"] = tuple(np.degrees(euler))
                except:
                    pass
            
            return state
            
        except Exception as e:
            print(f"Error getting simulation state: {e}")
            return {}
    
    def step_simulation(self):
        """Step the simulation forward"""
        if not self.connected:
            return
        
        if self.isaac_available:
            try:
                self.world.step(render=True)
            except Exception as e:
                print(f"Error stepping simulation: {e}")
    
    def reset_simulation(self):
        """Reset simulation to initial state"""
        if not self.connected:
            return
        
        try:
            if self.isaac_available:
                self.world.reset()
            
            # Reset internal state
            self.robot_state = RobotState()
            self._notify_gui_update()
            
        except Exception as e:
            print(f"Error resetting simulation: {e}")
    
    def _start_simulation_loop(self):
        """Start simulation update loop"""
        self.running = True
        self.simulation_thread = threading.Thread(target=self._simulation_loop)
        self.simulation_thread.daemon = True
        self.simulation_thread.start()
    
    def _start_mock_simulation(self):
        """Start mock simulation for testing without Isaac Sim"""
        self.connected = True
        self.running = True
        self.simulation_thread = threading.Thread(target=self._mock_simulation_loop)
        self.simulation_thread.daemon = True
        self.simulation_thread.start()
        print("Mock simulation started")
    
    def _simulation_loop(self):
        """Main simulation loop for Isaac Sim"""
        while self.running:
            try:
                self.step_simulation()
                time.sleep(1/60)  # 60 FPS
            except Exception as e:
                print(f"Simulation loop error: {e}")
                time.sleep(0.1)
    
    def _mock_simulation_loop(self):
        """Mock simulation loop for testing"""
        t = 0
        while self.running:
            try:
                # Simulate some movement
                t += 0.016  # 60 FPS
                
                # Mock joint movements
                self.robot_state.joint_positions["pitch1_1"] = 0.5 * np.sin(t * 0.5)
                self.robot_state.joint_positions["pitch1_2"] = 0.5 * np.cos(t * 0.3)
                self.robot_state.joint_positions["roll1"] = t * 0.1
                
                # Mock position changes
                x = 0.1 * np.sin(t * 0.2)
                y = 0.1 * np.cos(t * 0.2)
                self.robot_state.position = (x, y, 0.0)
                
                self._notify_gui_update()
                time.sleep(1/60)
                
            except Exception as e:
                print(f"Mock simulation error: {e}")
                time.sleep(0.1)
    
    def _euler_to_quaternion(self, roll: float, pitch: float, yaw: float) -> np.ndarray:
        """Convert Euler angles to quaternion"""
        cy = np.cos(yaw * 0.5)
        sy = np.sin(yaw * 0.5)
        cp = np.cos(pitch * 0.5)
        sp = np.sin(pitch * 0.5)
        cr = np.cos(roll * 0.5)
        sr = np.sin(roll * 0.5)

        w = cr * cp * cy + sr * sp * sy
        x = sr * cp * cy - cr * sp * sy
        y = cr * sp * cy + sr * cp * sy
        z = cr * cp * sy - sr * sp * cy

        return np.array([x, y, z, w])
    
    def _quaternion_to_euler(self, quat: np.ndarray) -> np.ndarray:
        """Convert quaternion to Euler angles"""
        x, y, z, w = quat
        
        # Roll (x-axis rotation)
        sinr_cosp = 2 * (w * x + y * z)
        cosr_cosp = 1 - 2 * (x * x + y * y)
        roll = np.arctan2(sinr_cosp, cosr_cosp)

        # Pitch (y-axis rotation)
        sinp = 2 * (w * y - z * x)
        if abs(sinp) >= 1:
            pitch = np.copysign(np.pi / 2, sinp)
        else:
            pitch = np.arcsin(sinp)

        # Yaw (z-axis rotation)
        siny_cosp = 2 * (w * z + x * y)
        cosy_cosp = 1 - 2 * (y * y + z * z)
        yaw = np.arctan2(siny_cosp, cosy_cosp)

        return np.array([roll, pitch, yaw])
    
    def add_gui_callback(self, callback):
        """Add callback for GUI updates"""
        self.gui_callbacks.append(callback)
    
    def _notify_gui_update(self):
        """Notify GUI of simulation updates"""
        state = self.get_simulation_state()
        for callback in self.gui_callbacks:
            try:
                callback(state)
            except Exception as e:
                print(f"GUI callback error: {e}")
    
    def get_joint_limits(self) -> Dict[str, Tuple[float, float]]:
        """Get joint limits for the robot"""
        # Based on URDF - these are currently set to 0,0 so we'll use reasonable defaults
        return {
            "pitch1_1": (-np.pi/2, np.pi/2),
            "pitch2_1": (-np.pi/2, np.pi/2),
            "roll1": (-np.pi, np.pi),
            "pitch1_2": (-np.pi/2, np.pi/2),
            "pitch2_2": (-np.pi/2, np.pi/2),
            "roll2": (-np.pi, np.pi),
            "roll3": (-np.pi, np.pi)
        }


# Singleton instance
_isaac_bridge = None

def get_isaac_bridge() -> IsaacSimBridge:
    """Get singleton Isaac Sim bridge instance"""
    global _isaac_bridge
    if _isaac_bridge is None:
        _isaac_bridge = IsaacSimBridge()
    return _isaac_bridge
