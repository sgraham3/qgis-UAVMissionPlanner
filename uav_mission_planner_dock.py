import os
import json
import xml.etree.ElementTree as ET
from qgis.PyQt.QtWidgets import (
    QDockWidget, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
    QTableWidget, QTableWidgetItem, QMessageBox, QFileDialog, QTabWidget,
    QGroupBox, QFormLayout, QDoubleSpinBox, QSpinBox, QComboBox, QLabel,
    QSizePolicy, QScrollArea, QHeaderView, QToolButton, QMenu, QAction, QSpacerItem,
    QCheckBox, QTabBar, QStackedWidget
)
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QColor
from qgis.gui import QgsRubberBand 
from qgis.core import (
    QgsProject, QgsCoordinateReferenceSystem, QgsCoordinateTransform,
    QgsPointXY, QgsRasterLayer, QgsGeometry, QgsWkbTypes, QgsMapLayer,
    QgsVectorLayer, QgsFeature, QgsField
)
from qgis.PyQt.QtCore import QVariant
from .mission_logic import Mission, MissionWaypoint, ArduPilotExporter, LitchiExporter, AltitudeMode, CameraSpecs, DroneSpecs
from .uav_map_tool import UAVAddWaypointTool
from .uav_polygon_tool import UAVPolygonTool
from .survey_math import SurveyMath
from .uav_roi_tool import UAVSetROITool

class UAVMissionPlannerDockWidget(QDockWidget):
    def __init__(self, iface, parent=None):
        super(UAVMissionPlannerDockWidget, self).__init__(parent)
        self.iface = iface
        self.mission = Mission()
        self.survey_geom = None
        self.drones = []
        self.home_location = None
        self.roi_location = None
        
        self.setWindowTitle("UAV Mission Planner")
        self.setMinimumWidth(350)

        self.area_rubberband = QgsRubberBand(self.iface.mapCanvas(), QgsWkbTypes.PolygonGeometry)
        self.area_rubberband.setColor(QColor(0, 0, 255, 60))
        self.area_rubberband.setStrokeColor(QColor(0, 0, 255, 200))
        self.area_rubberband.setWidth(2)
        
        self.home_rubberband = QgsRubberBand(self.iface.mapCanvas(), QgsWkbTypes.PointGeometry)
        self.home_rubberband.setColor(QColor(255, 0, 0))
        self.home_rubberband.setWidth(2)

        self.roi_rubberband = QgsRubberBand(self.iface.mapCanvas(), QgsWkbTypes.PointGeometry)
        self.roi_rubberband.setColor(QColor(255, 255, 0))
        self.roi_rubberband.setWidth(2)
        
        self.main_widget = QWidget()
        self.setWidget(self.main_widget)
        self.main_layout = QVBoxLayout(self.main_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Header with menu
        self._init_header()
        
        # Main Stacked Widget
        self.stack = QStackedWidget()
        self.main_layout.addWidget(self.stack)
        
        # Page 1: Setup
        self.tab_setup = QWidget()
        self.stack.addWidget(self.tab_setup)
        self._init_setup_tab()
        
        # Page 2: Mission Area
        self.tab_area = QWidget()
        self.stack.addWidget(self.tab_area)
        self._init_area_tab()
        
        # Page 3: Waypoints
        self.tab_waypoints = QWidget()
        self.stack.addWidget(self.tab_waypoints)
        self._init_waypoints_tab()
        
        # Tools
        self.tool_poly = UAVPolygonTool(self.iface.mapCanvas())
        self.tool_poly.polygonCreated.connect(self.on_polygon_created)
        self.tool_home = None
        self.tool_roi = None
        
        self._connect_signals()
        self._load_config()
        self.update_info()

    def _init_header(self):
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(5, 5, 5, 5)
        
        self.tab_bar = QTabBar()
        self.tab_bar.addTab("Setup")
        self.tab_bar.addTab("Mission")
        self.tab_bar.addTab("Waypoints")
        self.tab_bar.setCurrentIndex(0)
        header_layout.addWidget(self.tab_bar)
        
        header_layout.addStretch()
        
        self.btn_menu = QToolButton()
        self.btn_menu.setText("☰")
        self.btn_menu.setToolTip("Menu")
        self.btn_menu.setPopupMode(QToolButton.InstantPopup)
        
        self.menu_project = QMenu(self.btn_menu)
        
        action_load = QAction("Load Project", self.menu_project)
        action_load.triggered.connect(self.load_project)
        self.menu_project.addAction(action_load)
        
        action_save = QAction("Save Project", self.menu_project)
        action_save.triggered.connect(self.save_project)
        self.menu_project.addAction(action_save)
        
        self.menu_project.addSeparator()
        
        menu_export = QMenu("Export", self.menu_project)
        
        action_ardu = QAction("ArduPilot (.plan)", menu_export)
        action_ardu.triggered.connect(self.export_ardupilot)
        menu_export.addAction(action_ardu)
        
        action_litchi = QAction("Litchi (.csv)", menu_export)
        action_litchi.triggered.connect(self.export_litchi)
        menu_export.addAction(action_litchi)
        
        self.menu_project.addMenu(menu_export)
        
        self.btn_menu.setMenu(self.menu_project)
        header_layout.addWidget(self.btn_menu)
        
        self.main_layout.addWidget(header_widget)

    def _init_setup_tab(self):
        layout = QVBoxLayout(self.tab_setup)
        layout.setContentsMargins(5, 5, 5, 5)
        
        lbl_settings = QLabel("Settings")
        lbl_settings.setStyleSheet("font-weight: bold; font-size: 14px;")
        layout.addWidget(lbl_settings)
        
        tabs = QTabWidget()
        layout.addWidget(tabs)

        # Drone Tab
        tab_drone = QWidget()
        tabs.addTab(tab_drone, "Drone")
        drone_layout = QVBoxLayout(tab_drone)

        grp_drone = QGroupBox("Drone Model")
        form = QFormLayout()
        
        self.combo_drone = QComboBox()
        form.addRow("Model:", self.combo_drone)
        
        self.spin_battery_capacity = QSpinBox()
        self.spin_battery_capacity.setRange(0, 50000)
        self.spin_battery_capacity.setValue(5000)
        self.spin_battery_capacity.setSuffix(" mAh")
        form.addRow("Battery:", self.spin_battery_capacity)
        
        self.spin_flight_time = QSpinBox()
        self.spin_flight_time.setRange(0, 120)
        self.spin_flight_time.setValue(30)
        self.spin_flight_time.setSuffix(" min")
        form.addRow("Flight Time:", self.spin_flight_time)
        
        grp_drone.setLayout(form)
        drone_layout.addWidget(grp_drone)

        grp_camera = QGroupBox("Camera / Sensor")
        form_cam = QFormLayout()
        
        self.spin_sensor_w = QDoubleSpinBox()
        self.spin_sensor_w.setValue(13.2)
        self.spin_sensor_w.setDecimals(2)
        form_cam.addRow("Sensor W (mm):", self.spin_sensor_w)
        
        self.spin_sensor_h = QDoubleSpinBox()
        self.spin_sensor_h.setValue(8.8)
        self.spin_sensor_h.setDecimals(2)
        form_cam.addRow("Sensor H (mm):", self.spin_sensor_h)
        
        self.spin_focal = QDoubleSpinBox()
        self.spin_focal.setValue(8.8)
        self.spin_focal.setDecimals(2)
        form_cam.addRow("Focal (mm):", self.spin_focal)
        
        self.spin_img_w = QSpinBox()
        self.spin_img_w.setRange(0, 10000)
        self.spin_img_w.setValue(5472)
        form_cam.addRow("Image W (px):", self.spin_img_w)
        
        self.spin_img_h = QSpinBox()
        self.spin_img_h.setRange(0, 10000)
        self.spin_img_h.setValue(3648)
        form_cam.addRow("Image H (px):", self.spin_img_h)
        
        grp_camera.setLayout(form_cam)
        drone_layout.addWidget(grp_camera)
        drone_layout.addStretch()

        # Flight Tab
        tab_flight = QWidget()
        tabs.addTab(tab_flight, "Flight")
        flight_layout = QVBoxLayout(tab_flight)

        grp_flight = QGroupBox("Flight Parameters")
        form_flight = QFormLayout()
        
        self.spin_alt = QDoubleSpinBox()
        self.spin_alt.setRange(10, 500)
        self.spin_alt.setValue(50)
        form_flight.addRow("Altitude (m):", self.spin_alt)
        
        self.spin_overlap_side = QSpinBox()
        self.spin_overlap_side.setRange(0, 99)
        self.spin_overlap_side.setValue(70)
        form_flight.addRow("Side Overlap (%):", self.spin_overlap_side)
        
        self.spin_overlap_front = QSpinBox()
        self.spin_overlap_front.setRange(0, 99)
        self.spin_overlap_front.setValue(70)
        form_flight.addRow("Front Overlap (%):", self.spin_overlap_front)
        
        self.spin_angle = QSpinBox()
        self.spin_angle.setRange(0, 360)
        self.spin_angle.setValue(0)
        self.spin_angle.setEnabled(False)
        
        self.chk_auto_angle = QCheckBox("Auto-detect")
        self.chk_auto_angle.setChecked(True)
        
        angle_row = QHBoxLayout()
        angle_row.addWidget(self.spin_angle)
        angle_row.addWidget(self.chk_auto_angle)
        form_flight.addRow("Grid Angle (°):", angle_row)
        
        self.combo_dem = QComboBox()
        self.combo_dem.addItem("None (Flat)", None)
        form_flight.addRow("DEM Layer:", self.combo_dem)
        
        grp_flight.setLayout(form_flight)
        flight_layout.addWidget(grp_flight)
        flight_layout.addStretch()

        # Actions Tab
        tab_actions = QWidget()
        tabs.addTab(tab_actions, "Actions")
        actions_layout = QVBoxLayout(tab_actions)
        
        grp_actions = QGroupBox("Camera Actions")
        form = QFormLayout()
        
        # Stay For
        stay_row = QHBoxLayout()
        self.chk_stay = QCheckBox()
        self.spin_stay_time = QDoubleSpinBox()
        self.spin_stay_time.setRange(0, 60)
        self.spin_stay_time.setValue(0)
        self.spin_stay_time.setSuffix(" sec")
        self.spin_stay_time.setEnabled(False)
        self.chk_stay.toggled.connect(self.spin_stay_time.setEnabled)
        stay_row.addWidget(self.chk_stay)
        stay_row.addWidget(self.spin_stay_time)
        stay_row.addStretch()
        form.addRow("Stay For:", stay_row)
        
        # Auto-trigger
        self.chk_auto_trigger = QCheckBox("Auto-trigger by distance")
        self.chk_auto_trigger.setChecked(True)
        form.addRow("Take Photo:", self.chk_auto_trigger)
        
        # Start/Stop Recording
        rec_row = QHBoxLayout()
        self.chk_start_rec = QCheckBox("Start")
        self.chk_stop_rec = QCheckBox("Stop")
        rec_row.addWidget(self.chk_start_rec)
        rec_row.addWidget(self.chk_stop_rec)
        rec_row.addStretch()
        form.addRow("Recording:", rec_row)
        
        # Rotate Aircraft
        heading_row = QHBoxLayout()
        self.chk_heading = QCheckBox()
        self.spin_heading = QSpinBox()
        self.spin_heading.setRange(0, 360)
        self.spin_heading.setValue(0)
        self.spin_heading.setSuffix("°")
        self.spin_heading.setEnabled(False)
        self.chk_heading.toggled.connect(self.spin_heading.setEnabled)
        heading_row.addWidget(self.chk_heading)
        heading_row.addWidget(self.spin_heading)
        heading_row.addStretch()
        form.addRow("Heading:", heading_row)
        
        # Tilt Camera
        gimbal_row = QHBoxLayout()
        self.spin_gimbal_pitch = QSpinBox()
        self.spin_gimbal_pitch.setRange(-90, 0)
        self.spin_gimbal_pitch.setValue(-90)
        self.spin_gimbal_pitch.setSuffix("°")
        gimbal_row.addWidget(self.spin_gimbal_pitch)
        gimbal_row.addStretch()
        form.addRow("Gimbal Pitch:", gimbal_row)
        
        # ROI
        roi_row = QHBoxLayout()
        self.btn_set_roi = QPushButton("Set ROI")
        self.lbl_roi_status = QLabel("Not set")
        roi_row.addWidget(self.btn_set_roi)
        roi_row.addWidget(self.lbl_roi_status)
        roi_row.addStretch()
        form.addRow("ROI:", roi_row)
        
        grp_actions.setLayout(form)
        actions_layout.addWidget(grp_actions)
        actions_layout.addStretch()


    def _init_area_tab(self):
        layout = QVBoxLayout(self.tab_area)
        layout.setContentsMargins(5, 5, 5, 5)
        
        # Mission Type
        grp_type = QGroupBox("Mission Type")
        form_type = QFormLayout()
        self.combo_mission_type = QComboBox()
        self.combo_mission_type.addItem("Standard Grid", "standard")
        self.combo_mission_type.addItem("Bounding Box Grid", "bbox")
        self.combo_mission_type.addItem("Double Grid (Cross Hatch)", "double")
        form_type.addRow("Type:", self.combo_mission_type)
        grp_type.setLayout(form_type)
        layout.addWidget(grp_type)
        
        # Survey Area
        grp_area = QGroupBox("Survey Area")
        area_layout = QVBoxLayout()
        
        draw_row = QHBoxLayout()
        self.btn_draw_area = QPushButton("Draw Area")
        self.btn_draw_area.setToolTip("Draw survey area on map")
        draw_row.addWidget(self.btn_draw_area)
        
        self.btn_from_layer = QPushButton("From Layer")
        self.btn_from_layer.setToolTip("Use selected polygon from active layer")
        draw_row.addWidget(self.btn_from_layer)
        
        self.btn_clear_area = QPushButton("Clear")
        draw_row.addWidget(self.btn_clear_area)
        
        area_layout.addLayout(draw_row)
        self.lbl_area_status = QLabel("No area defined")
        area_layout.addWidget(self.lbl_area_status)
        grp_area.setLayout(area_layout)
        layout.addWidget(grp_area)
        
        # Home Position
        grp_home = QGroupBox("Home Position")
        home_layout = QHBoxLayout()
        self.lbl_home = QLabel("Not set")
        self.btn_set_home = QPushButton("Set Home")
        home_layout.addWidget(self.lbl_home)
        home_layout.addWidget(self.btn_set_home)
        grp_home.setLayout(home_layout)
        layout.addWidget(grp_home)
        
        # Info
        self.lbl_info = QLabel("GSD: N/A")
        layout.addWidget(self.lbl_info)
        
        layout.addStretch()
        
        # Generate Button
        self.btn_gen_grid = QPushButton("Generate Mission")
        layout.addWidget(self.btn_gen_grid)

    def _init_waypoints_tab(self):
        layout = QVBoxLayout(self.tab_waypoints)
        layout.setContentsMargins(5, 5, 5, 5)
        
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Lat", "Lon", "Alt"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.table)
        
        self.lbl_stats = QLabel("No mission generated.")
        layout.addWidget(self.lbl_stats)

    def _connect_signals(self):
        self.tab_bar.currentChanged.connect(self.stack.setCurrentIndex)
        
        # Setup Tab
        self.combo_drone.currentIndexChanged.connect(self.on_drone_changed)
        self.spin_battery_capacity.valueChanged.connect(self.update_mission_battery)
        self.spin_flight_time.valueChanged.connect(self.update_mission_battery)
        self.spin_sensor_w.valueChanged.connect(self.update_info)
        self.spin_sensor_h.valueChanged.connect(self.update_info)
        self.spin_focal.valueChanged.connect(self.update_info)
        self.spin_alt.valueChanged.connect(self.update_info)
        self.spin_overlap_front.valueChanged.connect(self.update_info)
        self.chk_auto_angle.toggled.connect(self.on_auto_angle_toggled)
        self.btn_set_roi.clicked.connect(self.start_setting_roi)

        # Area Tab
        self.btn_draw_area.clicked.connect(self.start_drawing_area)
        self.btn_from_layer.clicked.connect(self.set_area_from_layer)
        self.btn_clear_area.clicked.connect(self.clear_survey_area)
        self.btn_set_home.clicked.connect(self.start_setting_home)
        self.btn_gen_grid.clicked.connect(self.generate_grid)

    def _load_config(self):
        self.load_drones()
        self.populate_dem_layers()




    def save_project(self):
        filename, _ = QFileDialog.getSaveFileName(self, "Save Project", "", "JSON Files (*.json)")
        if not filename:
            return
            
        data = {
            "drone": {
                "sensor_w": self.spin_sensor_w.value(),
                "sensor_h": self.spin_sensor_h.value(),
                "focal": self.spin_focal.value(),
                "img_w": self.spin_img_w.value(),
                "img_h": self.spin_img_h.value(),
                "battery_mah": self.spin_battery_capacity.value(),
                "flight_time_min": self.spin_flight_time.value(),
                "index": self.combo_drone.currentIndex()
            },
            "flight": {
                "altitude": self.spin_alt.value(),
                "overlap_side": self.spin_overlap_side.value(),
                "overlap_front": self.spin_overlap_front.value(),
                "angle": self.spin_angle.value(),
                "dem_index": self.combo_dem.currentIndex(),
                "mission_type_idx": self.combo_mission_type.currentIndex()
            },
            "actions": {
                "gimbal_pitch": self.spin_gimbal_pitch.value(),
                "auto_trigger": self.chk_auto_trigger.isChecked(),
                "roi_location": self.roi_location,
                "stay_enabled": self.chk_stay.isChecked(),
                "stay_time": self.spin_stay_time.value(),
                "start_recording": self.chk_start_rec.isChecked(),
                "stop_recording": self.chk_stop_rec.isChecked(),
                "heading_enabled": self.chk_heading.isChecked(),
                "heading_value": self.spin_heading.value()
            }
        }
        
        if self.survey_geom:
            data["survey_geom_wkt"] = self.survey_geom.asWkt()
        if self.home_location:
            data["home_location"] = list(self.home_location)
            
        try:
            with open(filename, 'w') as f:
                json.dump(data, f, indent=4)
            QMessageBox.information(self, "Saved", "Project saved successfully.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not save project: {str(e)}")

    def load_project(self):
        filename, _ = QFileDialog.getOpenFileName(self, "Load Project", "", "JSON Files (*.json)")
        if not filename:
            return
            
        try:
            with open(filename, 'r') as f:
                data = json.load(f)
            
            # Restore Drone/Camera (support both old and new format)
            drone = data.get("drone", data.get("camera", {}))
            self.spin_sensor_w.setValue(drone.get("sensor_w", 13.2))
            self.spin_sensor_h.setValue(drone.get("sensor_h", 8.8))
            self.spin_focal.setValue(drone.get("focal", 8.8))
            self.spin_img_w.setValue(drone.get("img_w", 5472))
            self.spin_img_h.setValue(drone.get("img_h", 3648))
            self.spin_battery_capacity.setValue(drone.get("battery_mah", 5000))
            self.spin_flight_time.setValue(drone.get("flight_time_min", 30))
            if "index" in drone and drone["index"] < self.combo_drone.count():
                self.combo_drone.setCurrentIndex(drone["index"])
                
            # Restore Flight
            flight = data.get("flight", {})
            self.spin_alt.setValue(flight.get("altitude", 50))
            self.spin_overlap_side.setValue(flight.get("overlap_side", 70))
            self.spin_overlap_front.setValue(flight.get("overlap_front", 70))
            self.spin_angle.setValue(flight.get("angle", 0))
            if "dem_index" in flight and flight["dem_index"] < self.combo_dem.count():
                self.combo_dem.setCurrentIndex(flight["dem_index"])
                
            # Restore Mission Type Dropdown
            if "mission_type_idx" in flight and flight["mission_type_idx"] < self.combo_mission_type.count():
                self.combo_mission_type.setCurrentIndex(flight["mission_type_idx"])
            elif "cross_grid" in flight and flight["cross_grid"]:
                self.combo_mission_type.setCurrentIndex(2)
            elif "bbox" in flight and flight["bbox"]:
                self.combo_mission_type.setCurrentIndex(1)

            # Restore Actions
            actions = data.get("actions", {})
            self.spin_gimbal_pitch.setValue(actions.get("gimbal_pitch", -90))
            self.chk_auto_trigger.setChecked(actions.get("auto_trigger", True))
            self.chk_stay.setChecked(actions.get("stay_enabled", False))
            self.spin_stay_time.setValue(actions.get("stay_time", 0))
            self.chk_start_rec.setChecked(actions.get("start_recording", False))
            self.chk_stop_rec.setChecked(actions.get("stop_recording", False))
            self.chk_heading.setChecked(actions.get("heading_enabled", False))
            self.spin_heading.setValue(actions.get("heading_value", 0))
            self.roi_location = actions.get("roi_location")
            if self.roi_location:
                self.lbl_roi_status.setText(f"{self.roi_location[0]:.6f}, {self.roi_location[1]:.6f}")
                # Show roi marker on map
                canvas_crs = self.iface.mapCanvas().mapSettings().destinationCrs()
                wgs84 = QgsCoordinateReferenceSystem("EPSG:4326")
                if canvas_crs.authid() != wgs84.authid():
                    transform = QgsCoordinateTransform(wgs84, canvas_crs, QgsProject.instance())
                    pt = transform.transform(QgsPointXY(self.roi_location[1], self.roi_location[0]))
                    self.roi_rubberband.reset(QgsWkbTypes.PointGeometry)
                    self.roi_rubberband.addPoint(pt, True)
                    self.roi_rubberband.show()
                else:
                    self.roi_rubberband.reset(QgsWkbTypes.PointGeometry)
                    self.roi_rubberband.addPoint(QgsPointXY(self.roi_location[1], self.roi_location[0]), True)
                    self.roi_rubberband.show()

            # Restore Geometry
            wkt = data.get("survey_geom_wkt")
            if wkt:
                geom = QgsGeometry.fromWkt(wkt)
                self.on_polygon_created(geom)
            else:
                self.clear_survey_area()
            
            # Restore Home Location
            home = data.get("home_location")
            if home and len(home) >= 3:
                self.home_location = tuple(home)
                self.mission.home_location = self.home_location
                self.lbl_home.setText(f"{home[0]:.6f}, {home[1]:.6f}")
                # Show home marker on map
                canvas_crs = self.iface.mapCanvas().mapSettings().destinationCrs()
                wgs84 = QgsCoordinateReferenceSystem("EPSG:4326")
                if canvas_crs.authid() != wgs84.authid():
                    transform = QgsCoordinateTransform(wgs84, canvas_crs, QgsProject.instance())
                    pt = transform.transform(QgsPointXY(home[1], home[0]))
                    self.home_rubberband.reset(QgsWkbTypes.PointGeometry)
                    self.home_rubberband.addPoint(pt, True)
                    self.home_rubberband.show()
                else:
                    self.home_rubberband.reset(QgsWkbTypes.PointGeometry)
                    self.home_rubberband.addPoint(QgsPointXY(home[1], home[0]), True)
                    self.home_rubberband.show()
                
            QMessageBox.information(self, "Loaded", "Project loaded successfully.")
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not load project: {str(e)}")

    def load_drones(self):
        xml_path = os.path.join(os.path.dirname(__file__), 'drones.xml')
        if not os.path.exists(xml_path):
            return
        try:
            self.drones = DroneSpecs.load_drones(xml_path)
            self.combo_drone.clear()
            for drone in self.drones:
                self.combo_drone.addItem(drone.name, drone)
            if self.drones:
                for i, drone in enumerate(self.drones):
                    if "Mavic 3" in drone.name:
                        self.combo_drone.setCurrentIndex(i)
                        break
        except Exception as e:
            print(f"Error loading drones: {e}")

    def on_drone_changed(self, index):
        if index < 0 or index >= len(self.drones): 
            return
        drone = self.combo_drone.currentData()
        if drone:
            self.spin_sensor_w.blockSignals(True)
            self.spin_sensor_h.blockSignals(True)
            self.spin_focal.blockSignals(True)
            self.spin_img_w.blockSignals(True)
            self.spin_img_h.blockSignals(True)
            self.spin_battery_capacity.blockSignals(True)
            self.spin_flight_time.blockSignals(True)
            
            self.spin_sensor_w.setValue(drone.sensor_width)
            self.spin_sensor_h.setValue(drone.sensor_height)
            self.spin_focal.setValue(drone.focal_length)
            self.spin_img_w.setValue(drone.image_width)
            self.spin_img_h.setValue(drone.image_height)
            self.spin_battery_capacity.setValue(drone.battery_capacity_mah)
            self.spin_flight_time.setValue(drone.flight_time_min)
            
            self.spin_sensor_w.blockSignals(False)
            self.spin_sensor_h.blockSignals(False)
            self.spin_focal.blockSignals(False)
            self.spin_img_w.blockSignals(False)
            self.spin_img_h.blockSignals(False)
            self.spin_battery_capacity.blockSignals(False)
            self.spin_flight_time.blockSignals(False)
            
            self.update_info()
            self.update_mission_battery()

    def update_mission_battery(self):
        self.mission.flight_time_per_battery = self.spin_flight_time.value()
        self.mission.battery_capacity_mah = self.spin_battery_capacity.value()

    def start_setting_home(self):
        self.btn_set_home.setText("Click Map...")
        self.tool_home = UAVAddWaypointTool(self.iface.mapCanvas())
        self.tool_home.waypointCreated.connect(self.on_home_set)
        self.iface.mapCanvas().setMapTool(self.tool_home)

    def on_home_set(self, map_x, map_y):
        canvas_crs = self.iface.mapCanvas().mapSettings().destinationCrs()
        wgs84 = QgsCoordinateReferenceSystem("EPSG:4326")
        if canvas_crs.authid() != wgs84.authid():
            transform = QgsCoordinateTransform(canvas_crs, wgs84, QgsProject.instance())
            pt = transform.transform(QgsPointXY(map_x, map_y))
            lon, lat = pt.x(), pt.y()
        else:
            lon, lat = map_x, map_y
        
        alt = self.spin_alt.value()
        self.home_location = (lat, lon, alt)
        self.mission.home_location = self.home_location
        
        self.lbl_home.setText(f"{lat:.6f}, {lon:.6f}")
        self.btn_set_home.setText("Set Home")
        
        self.home_rubberband.reset(QgsWkbTypes.PointGeometry)
        self.home_rubberband.addPoint(QgsPointXY(map_x, map_y), True)
        self.home_rubberband.show()
        
        self.iface.mapCanvas().unsetMapTool(self.tool_home)
        self.tool_home = None



    def start_setting_roi(self):
        self.btn_set_roi.setText("Click Map...")
        self.tool_roi = UAVSetROITool(self.iface.mapCanvas())
        self.tool_roi.roiSet.connect(self.on_roi_set)
        self.iface.mapCanvas().setMapTool(self.tool_roi)

    def on_roi_set(self, map_x, map_y):
        canvas_crs = self.iface.mapCanvas().mapSettings().destinationCrs()
        wgs84 = QgsCoordinateReferenceSystem("EPSG:4326")
        if canvas_crs.authid() != wgs84.authid():
            transform = QgsCoordinateTransform(canvas_crs, wgs84, QgsProject.instance())
            pt = transform.transform(QgsPointXY(map_x, map_y))
            lon, lat = pt.x(), pt.y()
        else:
            lon, lat = map_x, map_y
        
        self.roi_location = (lat, lon, 0) # Assume ROI is at ground level
        self.mission.roi_location = self.roi_location
        
        self.lbl_roi_status.setText(f"{lat:.6f}, {lon:.6f}")
        self.btn_set_roi.setText("Set ROI")
        
        self.roi_rubberband.reset(QgsWkbTypes.PointGeometry)
        self.roi_rubberband.addPoint(QgsPointXY(map_x, map_y), True)
        self.roi_rubberband.show()
        
        self.iface.mapCanvas().unsetMapTool(self.tool_roi)
        self.tool_roi = None




    def populate_dem_layers(self):
        project = QgsProject.instance()
        if not project: return
        layers = project.mapLayers().values()
        for layer in layers:
            if isinstance(layer, QgsRasterLayer):
                self.combo_dem.addItem(layer.name(), layer)

    def on_auto_angle_toggled(self, checked):
        self.spin_angle.setEnabled(not checked)
        if checked and self.survey_geom:
            self.update_auto_angle()

    def update_auto_angle(self):
        if self.survey_geom and self.chk_auto_angle.isChecked():
            canvas_crs = self.iface.mapCanvas().mapSettings().destinationCrs()
            angle = SurveyMath.calculate_angle_from_polygon(self.survey_geom, canvas_crs)
            self.spin_angle.setValue(int(round(angle)))

    def get_camera(self):
        return CameraSpecs(
            sensor_width_mm=self.spin_sensor_w.value(),
            sensor_height_mm=self.spin_sensor_h.value(),
            focal_length_mm=self.spin_focal.value(),
            image_width_px=self.spin_img_w.value(),
            image_height_px=self.spin_img_h.value()
        )

    def update_info(self):
        cam = self.get_camera()
        alt = self.spin_alt.value()
        gsd = cam.calculate_gsd(alt)
        fp_w, fp_h = cam.calculate_footprint(alt)
        overlap_f = self.spin_overlap_front.value()
        spacing_front = fp_h * (1 - (overlap_f / 100.0))
        self.lbl_info.setText(
            f"GSD: {gsd:.2f} cm/px\n"
            f"Footprint: {fp_w:.1f}x{fp_h:.1f}m\n"
            f"Trigger Dist: {spacing_front:.1f}m"
        )

    def start_drawing_area(self):
        self.tool_poly.reset()
        self.iface.mapCanvas().setMapTool(self.tool_poly)
        
    def set_area_from_layer(self):
        layer = self.iface.activeLayer()
        if not layer:
            QMessageBox.warning(self, "Error", "No active layer selected.")
            return
        
        if layer.type() != QgsMapLayer.VectorLayer or layer.geometryType() != QgsWkbTypes.PolygonGeometry:
            QMessageBox.warning(self, "Error", "Active layer must be a Polygon vector layer.")
            return
        
        selection = layer.selectedFeatures()
        if len(selection) != 1:
            QMessageBox.warning(self, "Error", "Please select exactly one polygon feature.")
            return
            
        feat = selection[0]
        geom = feat.geometry()
        
        target_crs = self.iface.mapCanvas().mapSettings().destinationCrs()
        if layer.crs() != target_crs:
            ct = QgsCoordinateTransform(layer.crs(), target_crs, QgsProject.instance())
            geom.transform(ct)
            
        self.on_polygon_created(geom)
        
    def clear_survey_area(self):
        self.survey_geom = None
        self.home_location = None
        self.roi_location = None
        
        self.area_rubberband.reset(QgsWkbTypes.PolygonGeometry)
        self.area_rubberband.hide()
        self.home_rubberband.reset(QgsWkbTypes.PointGeometry)
        self.home_rubberband.hide()
        self.roi_rubberband.reset(QgsWkbTypes.PointGeometry)
        self.roi_rubberband.hide()
        
        self.lbl_home.setText("Not set")
        self.lbl_roi_status.setText("Not set")
        
        self.tool_poly.reset()
        self.iface.mapCanvas().unsetMapTool(self.tool_poly)
        
        project = QgsProject.instance()
        for layer_name in ["UAV Survey Area", "UAV Waypoints"]:
            layers = project.mapLayersByName(layer_name)
            if layers:
                layer = layers[0]
                layer.startEditing()
                layer.deleteFeatures([f.id() for f in layer.getFeatures()])
                layer.commitChanges()
                layer.triggerRepaint()
        
        self.mission.waypoints = []
        self.refresh_table()
        self.lbl_stats.setText("No mission generated.")
        
        self.iface.mapCanvas().refresh()
        QMessageBox.information(self, "Cleared", "Survey area cleared.")
        
    def on_polygon_created(self, geom):
        self.survey_geom = QgsGeometry(geom)
        
        # Update/Create Layer
        project = QgsProject.instance()
        layer_name = "UAV Survey Area"
        layers = project.mapLayersByName(layer_name)
        layer = None
        
        if layers:
            layer = layers[0]
        else:
            crs = self.iface.mapCanvas().mapSettings().destinationCrs().authid()
            layer = QgsVectorLayer(f"Polygon?crs={crs}", layer_name, "memory")
            project.addMapLayer(layer)
            
        layer.startEditing()
        layer.deleteFeatures([f.id() for f in layer.getFeatures()]) 
        f = QgsFeature()
        f.setGeometry(self.survey_geom)
        layer.addFeature(f)
        layer.commitChanges()
        layer.updateExtents()
        layer.triggerRepaint()
        
        self.area_rubberband.reset() 
        self.iface.mapCanvas().unsetMapTool(self.tool_poly)
        self.tool_poly.reset()
        self.iface.setActiveLayer(layer)
        
        self.update_auto_angle()

    def generate_grid(self):
        if not self.survey_geom:
            QMessageBox.warning(self, "Error", "Draw or Select survey area first.")
            return

        # Handle multipart
        if self.survey_geom.isMultipart():
            parts = self.survey_geom.asGeometryCollection()
            if parts:
                self.survey_geom = parts[0]  # Use first part
            else:
                QMessageBox.warning(self, "Error", "Survey area has no valid parts.")
                return

        # Check geometry validity
        if not self.survey_geom.isGeosValid():
            QMessageBox.warning(self, "Error", "Survey area geometry is invalid. Please redraw or select a valid polygon.")
            return

        # Check CRS
        canvas_crs = self.iface.mapCanvas().mapSettings().destinationCrs()
        if canvas_crs.isGeographic():
            QMessageBox.warning(self, "Warning", "Using Geographic CRS. Consider projecting to a suitable UTM zone for accurate calculations.")
        elif not canvas_crs.isValid():
            QMessageBox.warning(self, "Error", "Canvas CRS is invalid.")
            return

        cam = self.get_camera()
        alt = self.spin_alt.value()
        angle = self.spin_angle.value()
        ov_side = self.spin_overlap_side.value()
        ov_front = self.spin_overlap_front.value()
        dem_layer = self.combo_dem.currentData()
        dem_provider = dem_layer.dataProvider() if dem_layer else None

        # Determine Grid Flags from Dropdown
        m_type = self.combo_mission_type.currentData()

        double_grid = (m_type == "double")
        use_bbox = (m_type == "bbox")
        # Standard Grid: double=False, bbox=False

        peri = False

        try:
            cam = self.get_camera()
            debug_msg = f"Camera: focal={cam.focal_length}, sensor={cam.sensor_width}x{cam.sensor_height}\n"
            debug_msg += f"Alt={alt}, Angle={angle}, Side={ov_side}%, Front={ov_front}%\n"
            debug_msg += f"Geometry: {self.survey_geom.wkbType()}, valid={self.survey_geom.isGeosValid()}\n"
            debug_msg += f"CRS: {canvas_crs.authid()}"
            print(f"[UAV Debug] {debug_msg}")
            
            spacing_side, spacing_front = SurveyMath.calculate_spacings(cam, alt, ov_side, ov_front)
            debug_msg += f"\nSpacings: side={spacing_side:.2f}m, front={spacing_front:.2f}m"
            
            if spacing_side <= 0.1 or spacing_front <= 0.1:
                QMessageBox.warning(self, "Error", f"Invalid spacing calculated.\n\n{debug_msg}\n\nCheck camera settings (focal length must be > 0).")
                return
                
            self.mission.gimbal_pitch = self.spin_gimbal_pitch.value()
            self.mission.stay_time = self.spin_stay_time.value() if self.chk_stay.isChecked() else 0
            self.mission.start_recording = self.chk_start_rec.isChecked()
            self.mission.stop_recording = self.chk_stop_rec.isChecked()
            self.mission.fixed_heading = self.spin_heading.value() if self.chk_heading.isChecked() else None
            if self.chk_auto_trigger.isChecked():
                self.mission.photo_interval_dist = spacing_front
            else:
                self.mission.photo_interval_dist = 0

            canvas_crs = self.iface.mapCanvas().mapSettings().destinationCrs()
            waypoints = SurveyMath.generate_grid(
                self.survey_geom, angle, alt, ov_side, ov_front, cam,
                source_crs=canvas_crs, dem_provider=dem_provider, project=QgsProject,
                double_grid=double_grid, use_bbox=use_bbox, add_perimeter=peri
            )
            if not waypoints:
                QMessageBox.warning(self, "Error", f"No waypoints generated.\n\n{debug_msg}")
                return
        except Exception as e:
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, "Error", f"Failed to generate grid: {str(e)}")
            return
        self.mission.waypoints = waypoints
        self.mission.flight_time_per_battery = self.spin_flight_time.value()
        self.mission.battery_capacity_mah = self.spin_battery_capacity.value()
        self.mission.flight_speed = 5.0
        
        if self.home_location:
            self.mission.home_location = self.home_location

        # Create Waypoints Layer
        project = QgsProject.instance()
        canvas_crs = self.iface.mapCanvas().mapSettings().destinationCrs().authid()
        layer_name = "UAV Waypoints"
        layers = project.mapLayersByName(layer_name)
        layer = None

        if layers:
            layer = layers[0]
        else:
            layer = QgsVectorLayer(f"Point?crs={canvas_crs}", layer_name, "memory")

        layer.startEditing()
        layer.deleteFeatures([f.id() for f in layer.getFeatures()])

        # Ensure altitude field exists
        if layer.fields().indexFromName("altitude") == -1:
            layer.addAttribute(QgsField("altitude", QVariant.Double))
            # Commit and restart editing to update fields
            layer.commitChanges()
            layer.startEditing()

        # Transform from WGS84 to canvas CRS
        wgs84_crs = QgsCoordinateReferenceSystem("EPSG:4326")
        transform = QgsCoordinateTransform(wgs84_crs, QgsCoordinateReferenceSystem(canvas_crs), QgsProject.instance())

        for wp in waypoints:
            point_wgs = QgsPointXY(wp.lon, wp.lat)
            point_canvas = transform.transform(point_wgs)
            f = QgsFeature(layer.fields())
            f.setGeometry(QgsGeometry.fromPointXY(point_canvas))
            f.setAttribute("altitude", wp.alt)
            layer.addFeature(f)

        layer.commitChanges()
        layer.updateExtents()
        layer.triggerRepaint()

        if not layers:
            project.addMapLayer(layer)
            self.iface.setActiveLayer(layer)

        self.refresh_table()
        stats = self.mission.calculate_stats()
        battery = self.mission.calculate_battery_requirements()
        dist_km = stats['distance_m'] / 1000
        time_min = stats['flight_time_s'] / 60
        batteries_needed = battery['batteries_needed']
        
        stats_text = (
            f"Waypoints: {len(waypoints)}\n"
            f"Distance: {dist_km:.2f} km\n"
            f"Flight Time: {time_min:.1f} min\n"
            f"Photos: ~{stats['photo_count']}\n"
            f"─────────────────\n"
            f"Battery: {self.spin_battery_capacity.value()} mAh\n"
            f"Flight time/battery: {self.spin_flight_time.value()} min\n"
            f"Batteries needed: {batteries_needed}"
        )
        
        if batteries_needed > 1:
            swap_info = ", ".join([f"WP{idx}" for idx in battery['swap_points']])
            stats_text += f"\nSwap points: {swap_info}"
        
        if not self.home_location:
            stats_text += "\n⚠️ Home position not set"
        
        self.lbl_stats.setText(stats_text)
        self.stack.setCurrentIndex(1)
        self.tab_bar.setCurrentIndex(1)
        QMessageBox.information(self, "Generated", f"Mission generated with {len(waypoints)} waypoints.")

    def refresh_table(self):
        self.table.setRowCount(0)
        self.table.setUpdatesEnabled(False)
        max_display = 1000
        for i, wp in enumerate(self.mission.waypoints):
            if i >= max_display:
                break
            row = self.table.rowCount()
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(f"{wp.lat:.6f}"))
            self.table.setItem(row, 1, QTableWidgetItem(f"{wp.lon:.6f}"))
            self.table.setItem(row, 2, QTableWidgetItem(f"{wp.alt:.1f}"))
        self.table.setUpdatesEnabled(True)
        if len(self.mission.waypoints) > max_display:
            self.table.insertRow(self.table.rowCount())
            self.table.setItem(self.table.rowCount()-1, 0, QTableWidgetItem(f"... and {len(self.mission.waypoints) - max_display} more"))

    def export_ardupilot(self):
        if not self.mission.waypoints:
            QMessageBox.warning(self, "Error", "No mission generated to export.")
            return
        filename, _ = QFileDialog.getSaveFileName(self, "Export ArduPilot", "", "Plan Files (*.plan)")
        if filename:
            try:
                ArduPilotExporter.export(self.mission, filename)
                QMessageBox.information(self, "Success", "Exported to ArduPilot.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to export ArduPilot mission: {str(e)}")

    def export_litchi(self):
        if not self.mission.waypoints:
            QMessageBox.warning(self, "Error", "No mission generated to export.")
            return
        filename, _ = QFileDialog.getSaveFileName(self, "Export Litchi", "", "CSV Files (*.csv)")
        if filename:
            try:
                LitchiExporter.export(self.mission, filename)
                QMessageBox.information(self, "Success", "Exported to Litchi.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to export Litchi mission: {str(e)}")
