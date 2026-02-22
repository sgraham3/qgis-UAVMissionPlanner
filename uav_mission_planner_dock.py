import os
import json
import xml.etree.ElementTree as ET
from qgis.PyQt.QtWidgets import (
    QDockWidget, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
    QTableWidget, QTableWidgetItem, QMessageBox, QFileDialog, QTabWidget,
    QGroupBox, QFormLayout, QDoubleSpinBox, QSpinBox, QComboBox, QLabel,
    QSizePolicy, QScrollArea, QHeaderView, QToolButton, QMenu, QAction, QSpacerItem,
    QCheckBox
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
from .mission_logic import Mission, MissionWaypoint, ArduPilotExporter, LitchiExporter, AltitudeMode, CameraSpecs
from .uav_map_tool import UAVAddWaypointTool
from .uav_polygon_tool import UAVPolygonTool
from .survey_math import SurveyMath

class UAVMissionPlannerDockWidget(QDockWidget):
    def __init__(self, iface, parent=None):
        super(UAVMissionPlannerDockWidget, self).__init__(parent)
        self.iface = iface
        self.mission = Mission()
        self.survey_geom = None
        self.cameras = [] 
        
        self.setWindowTitle("UAV Mission Planner")
        self.setMinimumWidth(350)

        # Persistent RubberBand for the Survey Area
        self.area_rubberband = QgsRubberBand(self.iface.mapCanvas(), QgsWkbTypes.PolygonGeometry)
        self.area_rubberband.setColor(QColor(0, 0, 255, 60))
        self.area_rubberband.setStrokeColor(QColor(0, 0, 255, 200))
        self.area_rubberband.setWidth(2)
        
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
        
        # Tools
        self.tool_poly = UAVPolygonTool(self.iface.mapCanvas())
        self.tool_poly.polygonCreated.connect(self.on_polygon_created)
        
        # Initial Update
        self.update_info()

    def init_planning_tab(self):
        outer_layout = QVBoxLayout(self.tab_planning)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        
        # Top Toolbar / Header
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(5, 5, 5, 5)
        
        lbl_title = QLabel("<b>Mission Settings</b>")
        header_layout.addWidget(lbl_title)
        
        header_layout.addStretch()
        
        # Hamburger Menu Button
        self.btn_menu = QToolButton()
        self.btn_menu.setText("☰") 
        self.btn_menu.setToolTip("Project Menu")
        self.btn_menu.setPopupMode(QToolButton.InstantPopup)
        
        # Menu Actions
        self.menu_project = QMenu(self.btn_menu)
        
        action_load = QAction("Load Project", self.menu_project)
        action_load.triggered.connect(self.load_project)
        self.menu_project.addAction(action_load)
        
        action_save = QAction("Save Project", self.menu_project)
        action_save.triggered.connect(self.save_project)
        self.menu_project.addAction(action_save)
        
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
        
        # Camera Settings
        self.grp_cam = QGroupBox("Camera / Sensor")
        form_cam = QFormLayout()
        
        self.combo_camera = QComboBox()
        form_cam.addRow("Select Camera:", self.combo_camera)
        
        self.spin_sensor_w = QDoubleSpinBox()
        self.spin_sensor_w.setValue(13.2)
        form_cam.addRow("Sensor W (mm):", self.spin_sensor_w)
        
        self.spin_sensor_h = QDoubleSpinBox()
        self.spin_sensor_h.setValue(8.8)
        form_cam.addRow("Sensor H (mm):", self.spin_sensor_h)
        
        self.spin_focal = QDoubleSpinBox()
        self.spin_focal.setValue(8.8)
        form_cam.addRow("Focal Len (mm):", self.spin_focal)
        
        self.spin_img_w = QSpinBox()
        self.spin_img_w.setRange(0, 10000)
        self.spin_img_w.setValue(5472)
        form_cam.addRow("Image W (px):", self.spin_img_w)
        
        self.spin_img_h = QSpinBox()
        self.spin_img_h.setRange(0, 10000)
        self.spin_img_h.setValue(3648)
        form_cam.addRow("Image H (px):", self.spin_img_h)
        
        self.grp_cam.setLayout(form_cam)
        layout_cam.addWidget(self.grp_cam)
        layout_cam.addStretch() 
        
        # --- Tab: Flight ---
        tab_flight = QWidget()
        self.tabs_settings.addTab(tab_flight, "Flight")
        layout_flight = QVBoxLayout(tab_flight)
        
        # Flight Settings
        self.grp_flight = QGroupBox("Flight Parameters")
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
        
        self.chk_auto_angle = QCheckBox()
        self.chk_auto_angle.setChecked(True)
        self.chk_auto_angle.setText("Auto-detect")
        self.chk_auto_angle.toggled.connect(self.on_auto_angle_toggled)
        
        angle_row = QHBoxLayout()
        angle_row.addWidget(self.spin_angle)
        angle_row.addWidget(self.chk_auto_angle)
        form_flight.addRow("Grid Angle (°):", angle_row)
        
        self.combo_dem = QComboBox()
        self.combo_dem.addItem("None (Flat)", None)
        self.populate_dem_layers()
        form_flight.addRow("DEM Layer:", self.combo_dem)
        
        self.grp_flight.setLayout(form_flight)
        layout_flight.addWidget(self.grp_flight)
        layout_flight.addStretch() 
        
        # --- Bottom Area (Info & Actions) ---
        bottom_widget = QWidget()
        bottom_layout = QVBoxLayout(bottom_widget)
        bottom_layout.setContentsMargins(5, 5, 5, 5)
        
        # Info
        self.lbl_info = QLabel("GSD: N/A")
        bottom_layout.addWidget(self.lbl_info)
        
        # Actions
        draw_row = QHBoxLayout()
        self.btn_draw_area = QPushButton("Draw Area")
        self.btn_draw_area.setToolTip("Click to draw survey area on map")
        self.btn_draw_area.clicked.connect(self.start_drawing_area)
        draw_row.addWidget(self.btn_draw_area)
        
        self.btn_from_layer = QPushButton("From Selection")
        self.btn_from_layer.setToolTip("Use selected polygon from active layer")
        self.btn_from_layer.clicked.connect(self.set_area_from_layer)
        draw_row.addWidget(self.btn_from_layer)
        
        self.btn_clear_area = QPushButton("Clear")
        self.btn_clear_area.clicked.connect(self.clear_survey_area)
        self.btn_clear_area.setMaximumWidth(50)
        draw_row.addWidget(self.btn_clear_area)
        
        bottom_layout.addLayout(draw_row)
        
        self.btn_gen_grid = QPushButton("Generate Mission")
        self.btn_gen_grid.clicked.connect(self.generate_grid)
        bottom_layout.addWidget(self.btn_gen_grid)
        
        outer_layout.addWidget(bottom_widget)

        # Connect signals
        self.spin_alt.valueChanged.connect(self.update_info)
        self.spin_focal.valueChanged.connect(self.update_info)
        self.spin_overlap_front.valueChanged.connect(self.update_info)
        self.spin_sensor_w.valueChanged.connect(self.update_info)
        self.spin_sensor_h.valueChanged.connect(self.update_info)
        self.combo_camera.currentIndexChanged.connect(self.on_camera_changed)
        
        self.load_cameras()

    def save_project(self):
        filename, _ = QFileDialog.getSaveFileName(self, "Save Project", "", "JSON Files (*.json)")
        if not filename:
            return
            
        data = {
            "camera": {
                "sensor_w": self.spin_sensor_w.value(),
                "sensor_h": self.spin_sensor_h.value(),
                "focal": self.spin_focal.value(),
                "img_w": self.spin_img_w.value(),
                "img_h": self.spin_img_h.value(),
                "index": self.combo_camera.currentIndex()
            },
            "flight": {
                "altitude": self.spin_alt.value(),
                "overlap_side": self.spin_overlap_side.value(),
                "overlap_front": self.spin_overlap_front.value(),
                "angle": self.spin_angle.value(),
                "dem_index": self.combo_dem.currentIndex(),
                "mission_type_idx": self.combo_mission_type.currentIndex()
            }
        }
        
        if self.survey_geom:
            data["survey_geom_wkt"] = self.survey_geom.asWkt()
            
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
            
            # Restore Camera
            cam = data.get("camera", {})
            self.spin_sensor_w.setValue(cam.get("sensor_w", 13.2))
            self.spin_sensor_h.setValue(cam.get("sensor_h", 8.8))
            self.spin_focal.setValue(cam.get("focal", 8.8))
            self.spin_img_w.setValue(cam.get("img_w", 5472))
            self.spin_img_h.setValue(cam.get("img_h", 3648))
            if "index" in cam and cam["index"] < self.combo_camera.count():
                self.combo_camera.setCurrentIndex(cam["index"])
                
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
            # Fallback for old save files using booleans (optional but good practice)
            elif "cross_grid" in flight and flight["cross_grid"]:
                self.combo_mission_type.setCurrentIndex(2) # Double
            elif "bbox" in flight and flight["bbox"]:
                self.combo_mission_type.setCurrentIndex(1) # BBox
                
            # Restore Geometry
            wkt = data.get("survey_geom_wkt")
            if wkt:
                geom = QgsGeometry.fromWkt(wkt)
                self.on_polygon_created(geom) # Reuse layer creation logic
            else:
                self.clear_survey_area()
                
            QMessageBox.information(self, "Loaded", "Project loaded successfully.")
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not load project: {str(e)}")

    def load_cameras(self):
        xml_path = os.path.join(os.path.dirname(__file__), 'cameras.xml')
        if not os.path.exists(xml_path):
            return
        try:
            tree = ET.parse(xml_path)
            root = tree.getroot()
            self.cameras = []
            for cam_elem in root.findall('Camera'):
                name = cam_elem.find('name').text
                def get_float(tag):
                    elem = cam_elem.find(tag)
                    return float(elem.text) if (elem is not None and elem.text) else 0.0
                def get_int(tag):
                    elem = cam_elem.find(tag)
                    return int(float(elem.text)) if (elem is not None and elem.text) else 0
                focal = get_float('flen')
                img_w = get_int('imgw')
                img_h = get_int('imgh')
                sen_w = get_float('senw')
                sen_h = get_float('senh')
                cam = CameraSpecs(name, sen_w, sen_h, focal, img_w, img_h)
                self.cameras.append(cam)
            self.combo_camera.clear()
            for cam in self.cameras:
                self.combo_camera.addItem(cam.name, cam)
        except Exception as e:
            print(f"Error loading cameras: {e}")

    def on_camera_changed(self, index):
        if index < 0 or index >= len(self.cameras): return
        cam = self.combo_camera.currentData()
        if cam:
            self.spin_sensor_w.blockSignals(True)
            self.spin_sensor_h.blockSignals(True)
            self.spin_focal.blockSignals(True)
            self.spin_img_w.blockSignals(True)
            self.spin_img_h.blockSignals(True)
            self.spin_sensor_w.setValue(cam.sensor_width)
            self.spin_sensor_h.setValue(cam.sensor_height)
            self.spin_focal.setValue(cam.focal_length)
            self.spin_img_w.setValue(cam.image_width)
            self.spin_img_h.setValue(cam.image_height)
            self.spin_sensor_w.blockSignals(False)
            self.spin_sensor_h.blockSignals(False)
            self.spin_focal.blockSignals(False)
            self.spin_img_w.blockSignals(False)
            self.spin_img_h.blockSignals(False)
            self.update_info()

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
        self.btn_export_menu.setToolTip("Export mission to ArduPilot or Litchi formats")
        self.btn_export_menu.setPopupMode(QToolButton.InstantPopup)

        self.menu_export = QMenu(self.btn_export_menu)
        action_ardu = QAction("Export ArduPilot (.plan)", self.menu_export)
        action_ardu.triggered.connect(self.export_ardupilot)
        self.menu_export.addAction(action_ardu)

        action_litchi = QAction("Export Litchi (.csv)", self.menu_export)
        action_litchi.triggered.connect(self.export_litchi)
        self.menu_export.addAction(action_litchi)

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
        self.area_rubberband.reset() 
        self.tool_poly.reset()
        self.iface.mapCanvas().unsetMapTool(self.tool_poly)
        
        # Also clear the scratch layer if it exists
        project = QgsProject.instance()
        layers = project.mapLayersByName("UAV Survey Area")
        if layers:
            layer = layers[0]
            layer.startEditing()
            layer.deleteFeatures([f.id() for f in layer.getFeatures()])
            layer.commitChanges()
            layer.triggerRepaint()
            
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
                
            self.mission.photo_interval_dist = spacing_front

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
        dist_km = stats['distance_m'] / 1000
        time_min = stats['flight_time_s'] / 60
        self.lbl_stats.setText(
            f"Waypoints: {len(waypoints)} | Distance: {dist_km:.2f} km | "
            f"Time: {time_min:.1f} min | Photos: ~{stats['photo_count']}"
        )
        self.tabs.setCurrentIndex(1)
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
