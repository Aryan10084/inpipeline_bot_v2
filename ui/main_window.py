"""
Main application window with tabbed interface
"""

from PySide6.QtWidgets import (QMainWindow, QTabWidget, QStatusBar, 
                               QMenuBar, QMenu, QMessageBox, QDialog,
                               QVBoxLayout, QLabel, QLineEdit, QPushButton,
                               QCheckBox, QHBoxLayout, QWidget)
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QAction
import json
from pathlib import Path

from ui.calibration_tab import CalibrationTab
from ui.dashboard_tab import DashboardTab
from ui.telemetry_tab import TelemetryTab
from ui.joint_control_tab import JointControlTab
from ui.diagnostics_tab import DiagnosticsTab
from networking.production_api_client import ProductionAPIClient
from networking.production_ws_client import ProductionWebSocketClient
from networking.mock_data_generator import MockDataGenerator


class SettingsDialog(QDialog):
    """Settings configuration dialog"""
    def __init__(self, config, parent=None):
        super().__init__(parent)
        self.config = config
        self.setWindowTitle("Settings")
        self.setModal(True)
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout()
        
        # Pi IP
        ip_layout = QHBoxLayout()
        ip_layout.addWidget(QLabel("Pi IP Address:"))
        self.ip_input = QLineEdit(self.config.get("pi_ip", "192.168.1.100"))
        ip_layout.addWidget(self.ip_input)
        layout.addLayout(ip_layout)
        
        # Production mode only - no demo mode
        
        # Save button
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self.save_settings)
        layout.addWidget(save_btn)
        
        self.setLayout(layout)
    
    def save_settings(self):
        self.config["pi_ip"] = self.ip_input.text()
        
        # Save to file
        config_path = Path("config/settings.json")
        config_path.parent.mkdir(exist_ok=True)
        with open(config_path, 'w') as f:
            json.dump(self.config, f, indent=2)
        
        self.accept()


class MainWindow(QMainWindow):
    """Main application window"""
    
    connection_status_changed = Signal(bool)
    
    def __init__(self, config):
        super().__init__()
        self.config = config
        self.is_connected = False
        
        self.setWindowTitle("Pipeline Inspector Control Station")
        self.setGeometry(100, 100, 1400, 900)
        self.setMinimumSize(1200, 700)  # Set minimum window size
        
        # Check for mock mode
        self.mock_mode = config.get('mock_mode', False)
        
        # Initialize networking (real or mock)
        if self.mock_mode:
            self.mock_generator = MockDataGenerator()
            self.api_client = None  # Mock mode doesn't need API client
            self.ws_client = None  # Mock mode doesn't need WebSocket
        else:
            self.mock_generator = None
            self.api_client = ProductionAPIClient(config)
            self.ws_client = ProductionWebSocketClient(config)
        
        self.setup_ui()
        self.setup_menu()
        self.setup_connections()
        
        # Start connection check timer
        self.connection_timer = QTimer()
        self.connection_timer.timeout.connect(self.check_connection)
        self.connection_timer.start(2000)  # Check every 2 seconds
        
        # Auto-connect (WebSocket or mock)
        if self.mock_mode:
            # Wire up mock data to tabs
            self.mock_generator.telemetry_received.connect(self.telemetry_tab.update_telemetry)
            self.mock_generator.imu_data_received.connect(self.telemetry_tab.update_imu)
            self.mock_generator.joint_state_received.connect(self.joint_control_tab.update_joint_states)
        
        self.connect_to_robot()
    
    def setup_ui(self):
        """Setup the main UI components"""
        # Create tab widget
        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)
        
        # Create tabs
        self.calibration_tab = CalibrationTab(self.api_client)
        self.dashboard_tab = DashboardTab(self.api_client, self.ws_client)
        self.joint_control_tab = JointControlTab(self.api_client)
        self.telemetry_tab = TelemetryTab(self.ws_client)
        self.diagnostics_tab = DiagnosticsTab(self.ws_client)
        
        # Add tabs
        self.tabs.addTab(self.dashboard_tab, "Dashboard")
        self.tabs.addTab(self.joint_control_tab, "Joint Control")
        self.tabs.addTab(self.calibration_tab, "Calibration")
        self.tabs.addTab(self.telemetry_tab, "Telemetry")
        self.tabs.addTab(self.diagnostics_tab, "Diagnostics")
        
        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        
        self.connection_label = QLabel("Disconnected")
        self.connection_label.setStyleSheet("color: red; font-weight: bold;")
        self.status_bar.addPermanentWidget(self.connection_label)
        
        # Mode indicator
        if self.mock_mode:
            mode_label = QLabel("🎭 DEMO MODE")
            mode_label.setStyleSheet("color: orange; font-weight: bold; padding: 0 10px;")
        else:
            mode_label = QLabel("PRODUCTION")
            mode_label.setStyleSheet("color: green; font-weight: bold; padding: 0 10px;")
        self.status_bar.addPermanentWidget(mode_label)
    
    def setup_menu(self):
        """Setup menu bar"""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("File")
        
        settings_action = QAction("Settings", self)
        settings_action.triggered.connect(self.show_settings)
        file_menu.addAction(settings_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Connection menu
        conn_menu = menubar.addMenu("Connection")
        
        connect_action = QAction("Connect", self)
        connect_action.triggered.connect(self.connect_to_robot)
        conn_menu.addAction(connect_action)
        
        disconnect_action = QAction("Disconnect", self)
        disconnect_action.triggered.connect(self.disconnect_from_robot)
        conn_menu.addAction(disconnect_action)
        
        # Help menu
        help_menu = menubar.addMenu("Help")
        
        about_action = QAction("About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def setup_connections(self):
        """Setup signal/slot connections"""
        self.connection_status_changed.connect(self.update_connection_status)
        self.ws_client.connected.connect(lambda: self.connection_status_changed.emit(True))
        self.ws_client.disconnected.connect(lambda: self.connection_status_changed.emit(False))
        
        # Connect telemetry to diagnostics tab
        self.ws_client.telemetry_received.connect(self.diagnostics_tab.update_telemetry_data)
        
        # No simulation connections needed
    
    def check_connection(self):
        """Periodically check connection status"""
        status = self.api_client.check_connection()
        if status != self.is_connected:
            self.is_connected = status
            self.connection_status_changed.emit(status)
    
    def update_connection_status(self, connected):
        """Update connection status display"""
        if connected:
            self.connection_label.setText("Connected")
            self.connection_label.setStyleSheet("color: green; font-weight: bold;")
            self.status_bar.showMessage("Connected to robot", 3000)
        else:
            self.connection_label.setText("Disconnected")
            self.connection_label.setStyleSheet("color: red; font-weight: bold;")
            self.status_bar.showMessage("Disconnected from robot", 3000)
    
    def connect_to_robot(self):
        """Manually connect to robot"""
        if self.mock_mode:
            # Start mock data generator
            self.mock_generator.start()
            self.is_connected = True
            self.connection_status_changed.emit(True)
            self.connection_label.setText("Connected (Mock)")
            self.connection_label.setStyleSheet("color: orange; font-weight: bold;")
            self.status_bar.showMessage("🎭 Mock mode active - generating demo data", 3000)
        else:
            self.ws_client.connect_to_server()
            self.status_bar.showMessage("Connecting to robot...", 2000)
    
    def disconnect_from_robot(self):
        """Manually disconnect from robot"""
        if self.mock_mode:
            self.mock_generator.stop()
            self.is_connected = False
            self.connection_status_changed.emit(False)
            self.connection_label.setText("Disconnected")
            self.connection_label.setStyleSheet("color: red; font-weight: bold;")
        else:
            self.ws_client.disconnect()
        self.status_bar.showMessage("Disconnected", 2000)
    
    def show_settings(self):
        """Show settings dialog"""
        dialog = SettingsDialog(self.config, self)
        if dialog.exec():
            # Reload configuration
            self.api_client.update_config(self.config)
            self.ws_client.update_config(self.config)
            self.status_bar.showMessage("Settings saved", 3000)
            
            # Update demo mode indicator
            self.setup_ui()
    
    def show_about(self):
        """Show about dialog"""
        QMessageBox.about(
            self,
            "About Pipeline Inspector",
            "Pipeline Inspection Robot Control Software\n\n"
            "Version 1.0\n"
            "Built with PySide6 and Python\n\n"
            "Control interface for pipeline inspection robot\n"
            "with real-time telemetry and video streaming."
        )
    

    
    def keyPressEvent(self, event):
        """Handle keyboard shortcuts"""
        # Arrow keys for robot control (only on Dashboard or Joint Control tabs)
        current_tab = self.tabs.currentWidget()
        
        if current_tab == self.dashboard_tab or current_tab == self.joint_control_tab:
            if event.key() == Qt.Key_Up:
                self.api_client.move(0.3, 0)
                self.status_bar.showMessage("Forward", 500)
            elif event.key() == Qt.Key_Down:
                self.api_client.move(-0.3, 0)
                self.status_bar.showMessage("Backward", 500)
            elif event.key() == Qt.Key_Left:
                self.api_client.move(0, 0.5)
                self.status_bar.showMessage("Left", 500)
            elif event.key() == Qt.Key_Right:
                self.api_client.move(0, -0.5)
                self.status_bar.showMessage("Right", 500)
            elif event.key() == Qt.Key_Space:
                self.api_client.stop()
                self.status_bar.showMessage("STOP", 1000)
        
        super().keyPressEvent(event)
    
    def keyReleaseEvent(self, event):
        """Handle key release - auto-stop on arrow key release"""
        current_tab = self.tabs.currentWidget()
        
        if current_tab == self.dashboard_tab or current_tab == self.joint_control_tab:
            if event.key() in [Qt.Key_Up, Qt.Key_Down, Qt.Key_Left, Qt.Key_Right]:
                if not event.isAutoRepeat():  # Ignore auto-repeat
                    self.api_client.stop()
                    self.status_bar.showMessage("Stopped", 500)
        
        super().keyReleaseEvent(event)
    
    def closeEvent(self, event):
        """Handle window close event"""
        self.ws_client.disconnect()
        event.accept()
