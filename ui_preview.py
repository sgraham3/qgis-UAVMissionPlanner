import sys
from pathlib import Path

from qgis.PyQt.QtWidgets import (
    QApplication, QDockWidget, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QMessageBox, QFileDialog, QTabWidget,
    QGroupBox, QFormLayout, QDoubleSpinBox, QSpinBox, QComboBox, QLabel,
    QSizePolicy, QScrollArea, QHeaderView, QToolButton, QMenu, QAction, QCheckBox
)
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QColor

# UI Preview Class
class UAVMissionPlannerDockWidgetPreview(QDockWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("UAV Mission Planner (UI Preview)")
        self.resize(350, 600)

        # Main Container
        self.main_widget = QWidget()
        self.setWidget(self.main_widget)
        self.main_layout = QVBoxLayout(self.main_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)

        # Tabs
        self.tabs = QTabWidget()
        self.main_layout.addWidget(self.tabs)

        # --- TAB 1: Planning ---
        self.tab_planning = QWidget()
        self.tabs.addTab(self.tab_planning, "Planning")
        self.init_planning_tab()

        # --- TAB 2: Export ---
        self.tab_export = QWidget()
        self.tabs.addTab(self.tab_export, "Export")
        self.init_export_tab()

    def init_planning_tab(self):
        outer_layout = QVBoxLayout(self.tab_planning)
        outer_layout.setContentsMargins(0, 0, 0, 0)

        # 1. Header (Project Menu)
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(5, 5, 5, 5)

        lbl_title = QLabel("<b>Mission Settings</b>")
        header_layout.addWidget(lbl_title)

        header_layout.addStretch()

        self.btn_menu = QToolButton()
        self.btn_menu.setText("☰")
        self.btn_menu.setPopupMode(QToolButton.InstantPopup)
        self.menu_project = QMenu(self.btn_menu)
        self.menu_project.addAction("Load Project")
        self.menu_project.addAction("Save Project")
        self.btn_menu.setMenu(self.menu_project)
        header_layout.addWidget(self.btn_menu)

        outer_layout.addWidget(header_widget)

        # 2. Mission Type Controls (Moved Above Tabs)
        mission_type_grp = QGroupBox("Mission Type")
        mission_type_layout = QFormLayout()

        self.combo_mission_type = QComboBox()
        self.combo_mission_type.addItem("Standard Grid (Polygon)", "standard")
        self.combo_mission_type.addItem("Simple Grid (Bounding Box)", "bbox")
        self.combo_mission_type.addItem("Double Grid (Cross Hatch)", "double")
        mission_type_layout.addRow("Type:", self.combo_mission_type)

        mission_type_grp.setLayout(mission_type_layout)
        outer_layout.addWidget(mission_type_grp)

        # 3. Scroll Area for Parameters
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(0)
        content = QWidget()
        scroll.setWidget(content)
        outer_layout.addWidget(scroll)

        layout = QVBoxLayout(content)

        # 4. Sub-Tabs for Camera / Flight
        self.tabs_settings = QTabWidget()
        layout.addWidget(self.tabs_settings)

        # --- Tab: Camera ---
        tab_camera = QWidget()
        self.tabs_settings.addTab(tab_camera, "Camera")
        layout_cam = QVBoxLayout(tab_camera)

        self.grp_cam = QGroupBox("Camera / Sensor")
        form_cam = QFormLayout()
        self.combo_camera = QComboBox()
        self.combo_camera.addItem("Custom")
        form_cam.addRow("Select Camera:", self.combo_camera)
        form_cam.addRow("Sensor W (mm):", QDoubleSpinBox())
        form_cam.addRow("Sensor H (mm):", QDoubleSpinBox())
        form_cam.addRow("Focal Len (mm):", QDoubleSpinBox())
        form_cam.addRow("Image W (px):", QSpinBox())
        form_cam.addRow("Image H (px):", QSpinBox())
        self.grp_cam.setLayout(form_cam)
        layout_cam.addWidget(self.grp_cam)
        layout_cam.addStretch()

        # --- Tab: Flight ---
        tab_flight = QWidget()
        self.tabs_settings.addTab(tab_flight, "Flight")
        layout_flight = QVBoxLayout(tab_flight)

        self.grp_flight = QGroupBox("Flight Parameters")
        form_flight = QFormLayout()
        form_flight.addRow("Altitude (m):", QDoubleSpinBox())
        form_flight.addRow("Side Overlap (%):", QSpinBox())
        form_flight.addRow("Front Overlap (%):", QSpinBox())
        form_flight.addRow("Grid Angle:", QSpinBox())
        form_flight.addRow("DEM Layer:", QComboBox())
        self.grp_flight.setLayout(form_flight)
        layout_flight.addWidget(self.grp_flight)
        layout_flight.addStretch()

        # 5. Bottom Area (Info & Actions)
        bottom_widget = QWidget()
        bottom_layout = QVBoxLayout(bottom_widget)
        bottom_layout.setContentsMargins(5, 5, 5, 5)

        self.lbl_info = QLabel("GSD: 2.54 cm/px\nTrigger: 15.2m")
        bottom_layout.addWidget(self.lbl_info)

        draw_row = QHBoxLayout()
        draw_row.addWidget(QPushButton("Draw Area"))
        draw_row.addWidget(QPushButton("From Selection"))
        draw_row.addWidget(QPushButton("Clear"))
        bottom_layout.addLayout(draw_row)

        bottom_layout.addWidget(QPushButton("Generate Mission"))

        outer_layout.addWidget(bottom_widget)

    def init_export_tab(self):
        layout = QVBoxLayout(self.tab_export)

        # 1. Header with Hamburger Menu
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(5, 5, 5, 5)

        lbl_title = QLabel("<b>Mission Review</b>")
        header_layout.addWidget(lbl_title)

        header_layout.addStretch()

        self.btn_export_menu = QToolButton()
        self.btn_export_menu.setText("☰")
        self.btn_export_menu.setPopupMode(QToolButton.InstantPopup)

        self.menu_export = QMenu(self.btn_export_menu)
        self.menu_export.addAction("Export ArduPilot (.plan)")
        self.menu_export.addAction("Export Litchi (.csv)")

        self.btn_export_menu.setMenu(self.menu_export)
        header_layout.addWidget(self.btn_export_menu)

        layout.addWidget(header_widget)

        # 2. Table
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Lat", "Lon", "Alt"])
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.table)

        # 3. Stats
        self.lbl_stats = QLabel("No mission generated.")
        layout.addWidget(self.lbl_stats)

# Function to show the preview
def show_preview():
    dock = UAVMissionPlannerDockWidgetPreview()
    dock.show()
    return dock

if __name__ == "__main__":
    show_preview()
