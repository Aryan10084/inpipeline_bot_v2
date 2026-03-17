"""
Telemetry data parsing and filtering
"""

import numpy as np
from collections import deque
from typing import Dict, Any


class TelemetryParser:
    """Parse and filter telemetry data"""
    
    def __init__(self, buffer_size=10):
        self.buffer_size = buffer_size
        
        # Moving average buffers
        self.imu_roll_buffer = deque(maxlen=buffer_size)
        self.imu_pitch_buffer = deque(maxlen=buffer_size)
        self.imu_yaw_buffer = deque(maxlen=buffer_size)
        self.gas_buffer = deque(maxlen=buffer_size)
        self.temp_buffer = deque(maxlen=buffer_size)
        self.pressure_buffer = deque(maxlen=buffer_size)
        self.battery_buffer = deque(maxlen=buffer_size)
    
    def parse(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """Parse raw telemetry data
        
        Args:
            raw_data: Raw telemetry dictionary
            
        Returns:
            Parsed and filtered telemetry data
        """
        parsed = {}
        
        # Parse IMU data
        if 'imu' in raw_data:
            imu = raw_data['imu']
            self.imu_roll_buffer.append(imu.get('roll', 0))
            self.imu_pitch_buffer.append(imu.get('pitch', 0))
            self.imu_yaw_buffer.append(imu.get('yaw', 0))
            
            parsed['imu'] = {
                'roll': self._moving_average(self.imu_roll_buffer),
                'pitch': self._moving_average(self.imu_pitch_buffer),
                'yaw': self._moving_average(self.imu_yaw_buffer),
                'roll_raw': imu.get('roll', 0),
                'pitch_raw': imu.get('pitch', 0),
                'yaw_raw': imu.get('yaw', 0)
            }
        
        # Parse encoder data
        parsed['encL'] = raw_data.get('encL', 0)
        parsed['encR'] = raw_data.get('encR', 0)
        
        # Parse and filter gas sensor
        gas = raw_data.get('gas', 0)
        self.gas_buffer.append(gas)
        parsed['gas'] = self._moving_average(self.gas_buffer)
        parsed['gas_raw'] = gas
        
        # Parse and filter temperature
        temp = raw_data.get('temp', 0)
        self.temp_buffer.append(temp)
        parsed['temp'] = self._moving_average(self.temp_buffer)
        parsed['temp_raw'] = temp
        
        # Parse and filter pressure
        pressure = raw_data.get('pressure', 0)
        self.pressure_buffer.append(pressure)
        parsed['pressure'] = self._moving_average(self.pressure_buffer)
        parsed['pressure_raw'] = pressure
        
        # Parse and filter battery
        battery = raw_data.get('battery', 0)
        self.battery_buffer.append(battery)
        parsed['battery'] = self._moving_average(self.battery_buffer)
        parsed['battery_raw'] = battery
        
        return parsed
    
    def _moving_average(self, buffer):
        """Calculate moving average of buffer"""
        if len(buffer) == 0:
            return 0.0
        return sum(buffer) / len(buffer)
    
    def reset(self):
        """Reset all buffers"""
        self.imu_roll_buffer.clear()
        self.imu_pitch_buffer.clear()
        self.imu_yaw_buffer.clear()
        self.gas_buffer.clear()
        self.temp_buffer.clear()
        self.pressure_buffer.clear()
        self.battery_buffer.clear()


class OrientationFilter:
    """Complementary filter for IMU orientation"""
    
    def __init__(self, alpha=0.98):
        self.alpha = alpha  # Complementary filter coefficient
        self.roll = 0.0
        self.pitch = 0.0
        self.yaw = 0.0
    
    def update(self, accel_roll, accel_pitch, gyro_roll, gyro_pitch, gyro_yaw, dt):
        """Update orientation estimate
        
        Args:
            accel_roll: Roll from accelerometer
            accel_pitch: Pitch from accelerometer
            gyro_roll: Roll rate from gyroscope
            gyro_pitch: Pitch rate from gyroscope
            gyro_yaw: Yaw rate from gyroscope
            dt: Time delta in seconds
        """
        # Complementary filter for roll and pitch
        self.roll = self.alpha * (self.roll + gyro_roll * dt) + (1 - self.alpha) * accel_roll
        self.pitch = self.alpha * (self.pitch + gyro_pitch * dt) + (1 - self.alpha) * accel_pitch
        
        # Integrate yaw (no accelerometer correction)
        self.yaw += gyro_yaw * dt
        
        # Normalize yaw to 0-360
        self.yaw = self.yaw % 360
        
        return self.roll, self.pitch, self.yaw
    
    def reset(self):
        """Reset filter state"""
        self.roll = 0.0
        self.pitch = 0.0
        self.yaw = 0.0
