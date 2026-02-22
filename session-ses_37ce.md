# Project review for improvements

**Session ID:** ses_37ce847e6ffeEFnAtQSR3IN754
**Created:** 2/21/2026, 9:04:55 PM
**Updated:** 2/21/2026, 9:05:58 PM

---

## User

review project and see where can improve

---

## Assistant (Build · glm-5-free · 4.6s)

_Thinking:_

The user wants me to review their project and suggest improvements. Let me start by exploring the codebase structure to understand what this project is about and identify areas for improvement.

**Tool: glob**

**Input:**
```json
{
  "pattern": "**/*.py"
}
```

**Output:**
```
C:\Users\vm\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins\UAVMissionPlanner\survey_math.py
C:\Users\vm\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins\UAVMissionPlanner\uav_mission_planner_dock.py
C:\Users\vm\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins\UAVMissionPlanner\uav_mission_planner_plugin.py
C:\Users\vm\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins\UAVMissionPlanner\ui_preview.py
C:\Users\vm\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins\UAVMissionPlanner\uav_polygon_tool.py
C:\Users\vm\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins\UAVMissionPlanner\__init__.py
C:\Users\vm\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins\UAVMissionPlanner\mission_logic.py
C:\Users\vm\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins\UAVMissionPlanner\uav_mission_planner_dialog.py
C:\Users\vm\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins\UAVMissionPlanner\uav_map_tool.py
```

**Tool: glob**

**Input:**
```json
{
  "pattern": "**/*.json"
}
```

**Output:**
```
No files found
```

**Tool: glob**

**Input:**
```json
{
  "pattern": "**/*.md"
}
```

**Output:**
```
No files found
```

**Tool: glob**

**Input:**
```json
{
  "pattern": "**/*.ui"
}
```

**Output:**
```
No files found
```

---

## Assistant (Build · glm-5-free · 6.9s)

_Thinking:_

Let me read the main files to understand the project structure and identify areas for improvement. I'll start with the main plugin file and core files.

**Tool: read**

**Input:**
```json
{
  "filePath": "C:\\Users\\vm\\AppData\\Roaming\\QGIS\\QGIS3\\profiles\\default\\python\\plugins\\UAVMissionPlanner\\uav_mission_planner_plugin.py"
}
```

**Output:**
```
<path>C:\Users\vm\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins\UAVMissionPlanner\uav_mission_planner_plugin.py</path>
<type>file</type>
<content>1: from qgis.PyQt.QtWidgets import QAction
2: from qgis.PyQt.QtGui import QIcon
3: from qgis.PyQt.QtCore import Qt
4: from qgis.core import QgsProject
5: from .uav_mission_planner_dock import UAVMissionPlannerDockWidget
6: import os
7: 
8: class UAVMissionPlannerPlugin:
9:     def __init__(self, iface):
10:         self.iface = iface
11:         self.plugin_dir = os.path.dirname(__file__)
12:         self.actions = []
13:         self.menu = '&UAV Mission Planner'
14:         self.dock_widget = None
15: 
16:     def initGui(self):
17:         # Create Action
18:         icon_path = os.path.join(self.plugin_dir, 'icon.svg')
19:         self.action = QAction(QIcon(icon_path), 'UAV Mission Planner', self.iface.mainWindow())
20:         self.action.triggered.connect(self.run)
21:         
22:         # Add to Toolbar and Menu
23:         self.iface.addToolBarIcon(self.action)
24:         self.iface.addPluginToMenu(self.menu, self.action)
25:         self.actions.append(self.action)
26: 
27:     def unload(self):
28:         # Remove Dock Widget
29:         if self.dock_widget:
30:             self.iface.removeDockWidget(self.dock_widget)
31:             
32:         for action in self.actions:
33:             self.iface.removePluginMenu('&UAV Mission Planner', action)
34:             self.iface.removeToolBarIcon(action)
35: 
36:     def run(self):
37:         if not self.dock_widget:
38:             self.dock_widget = UAVMissionPlannerDockWidget(self.iface)
39:             # Add dock widget to QGIS interface (Right side by default)
40:             self.iface.addDockWidget(Qt.RightDockWidgetArea, self.dock_widget)
41:         
42:         self.dock_widget.show()

(End of file - total 42 lines)
</content>
```

**Tool: read**

**Input:**
```json
{
  "filePath": "C:\\Users\\vm\\AppData\\Roaming\\QGIS\\QGIS3\\profiles\\default\\python\\plugins\\UAVMissionPlanner\\mission_logic.py"
}
```

**Output:**
```
<path>C:\Users\vm\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins\UAVMissionPlanner\mission_logic.py</path>
<type>file</type>
<content>1: import json
2: import csv
3: import math
4: from enum import Enum
5: 
6: class AltitudeMode(Enum):
7:     RELATIVE = 0 
8:     ABSOLUTE = 1 
9:     TERRAIN = 2  
10: 
11: class CameraSpecs:
12:     def __init__(self, name="Custom", sensor_width_mm=13.2, sensor_height_mm=8.8, focal_length_mm=8.8, image_width_px=5472, image_height_px=3648):
13:         self.name = name
14:         self.sensor_width = sensor_width_mm
15:         self.sensor_height = sensor_height_mm
16:         self.focal_length = focal_length_mm
17:         self.image_width = image_width_px
18:         self.image_height = image_height_px
19: 
20:     def calculate_footprint(self, altitude_m):
21:         if self.focal_length <= 0: return (0,0)
22:         w = (self.sensor_width * altitude_m) / self.focal_length
23:         h = (self.sensor_height * altitude_m) / self.focal_length
24:         return (w, h)
25: 
26:     def calculate_gsd(self, altitude_m):
27:         if self.focal_length <= 0 or self.image_width <= 0: return 0
28:         gsd_m = (self.sensor_width / self.image_width) * (altitude_m / self.focal_length)
29:         return gsd_m * 100
30: 
31: class MissionWaypoint:
32:     def __init__(self, lat, lon, alt, alt_mode=AltitudeMode.RELATIVE):
33:         self.lat = lat
34:         self.lon = lon
35:         self.alt = alt
36:         self.alt_mode = alt_mode
37:         self.speed = 5.0 
38:         self.heading = 0.0 
39:         self.gimbal_pitch = -90.0 
40:         self.actions = [] 
41:         self.curve_size = 0.0 
42: 
43:     def to_dict(self):
44:         return {
45:             'lat': self.lat,
46:             'lon': self.lon,
47:             'alt': self.alt,
48:             'alt_mode': self.alt_mode.value,
49:             'speed': self.speed,
50:             'heading': self.heading,
51:             'gimbal_pitch': self.gimbal_pitch
52:         }
53: 
54: class Mission:
55:     def __init__(self):
56:         self.waypoints = []
57:         self.home_location = None 
58:         # Global settings for the mission (e.g. calculated from last survey generation)
59:         self.photo_interval_dist = 0.0 
60: 
61:     def add_waypoint(self, wp):
62:         self.waypoints.append(wp)
63: 
64:     def clear(self):
65:         self.waypoints = []
66:         self.photo_interval_dist = 0.0
67: 
68: class ArduPilotExporter:
69:     @staticmethod
70:     def export(mission, filepath):
71:         mission_items = []
72:         seq = 0
73:         
74:         # Home position (Item 0)
75:         home_lat = mission.home_location[0] if mission.home_location else (mission.waypoints[0].lat if mission.waypoints else 0)
76:         home_lon = mission.home_location[1] if mission.home_location else (mission.waypoints[0].lon if mission.waypoints else 0)
77:         home_alt = mission.home_location[2] if mission.home_location else 0
78:         
79:         # Note: In .plan format, item 0 is plannedHomePosition usually, 
80:         # but in the items list, sometimes it starts with takeoff.
81:         # We will follow the QGC Plan format structure where items list are the mission commands.
82:         
83:         # Add Camera Trigger Command if interval is set
84:         if mission.photo_interval_dist > 0:
85:             # MAV_CMD_DO_SET_CAM_TRIGG_DIST = 206
86:             item = {
87:                 "autoContinue": True,
88:                 "command": 206,
89:                 "doJumpId": seq + 1,
90:                 "frame": 2, # MAV_FRAME_MISSION
91:                 "params": [
92:                     mission.photo_interval_dist, # Param 1: Distance
93:                     0, # Param 2: Shutter integration (0=ignore)
94:                     1, # Param 3: Trigger immediately (1=yes)
95:                     0, 0, 0, 0
96:                 ],
97:                 "type": "SimpleItem"
98:             }
99:             mission_items.append(item)
100:             seq += 1
101: 
102:         # Waypoints
103:         for wp in mission.waypoints:
104:             frame = 3 
105:             if wp.alt_mode == AltitudeMode.ABSOLUTE:
106:                 frame = 0
107:             elif wp.alt_mode == AltitudeMode.TERRAIN:
108:                 frame = 10
109:             
110:             item = {
111:                 "autoContinue": True,
112:                 "command": 16, 
113:                 "doJumpId": seq + 1,
114:                 "frame": frame,
115:                 "params": [
116:                     0, 0, 0, 0,
117:                     wp.lat,
118:                     wp.lon,
119:                     wp.alt
120:                 ],
121:                 "type": "SimpleItem"
122:             }
123:             mission_items.append(item)
124:             seq += 1
125: 
126:         plan = {
127:             "fileType": "Plan",
128:             "geoFence": {"circles": [], "polygons": [], "version": 2},
129:             "groundStation": "QGIS UAV Plugin",
130:             "mission": {
131:                 "cruiseSpeed": 15,
132:                 "firmwareType": 12, 
133:                 "hoverSpeed": 5,
134:                 "items": mission_items,
135:                 "plannedHomePosition": [home_lat, home_lon, home_alt],
136:                 "vehicleType": 2, 
137:                 "version": 2
138:             },
139:             "rallyPoints": {"points": [], "version": 2},
140:             "version": 1
141:         }
142:         
143:         with open(filepath, 'w') as f:
144:             json.dump(plan, f, indent=4)
145: 
146: class LitchiExporter:
147:     @staticmethod
148:     def export(mission, filepath):
149:         headers = [
150:             "latitude", "longitude", "altitude(m)", "heading(deg)", 
151:             "curvesize(m)", "rotationdir", "gimbalmode", "gimbalpitchangle", 
152:             "actiontype1", "actionparam1", "actiontype2", "actionparam2",
153:             "actiontype3", "actionparam3", "actiontype4", "actionparam4",
154:             "actiontype5", "actionparam5", "actiontype6", "actionparam6",
155:             "actiontype7", "actionparam7", "actiontype8", "actionparam8",
156:             "actiontype9", "actionparam9", "actiontype10", "actionparam10",
157:             "actiontype11", "actionparam11", "actiontype12", "actionparam12",
158:             "actiontype13", "actionparam13", "actiontype14", "actionparam14",
159:             "actiontype15", "actionparam15", "altitudemode", "speed(m/s)", 
160:             "poi_latitude", "poi_longitude", "poi_altitude(m)", "poi_altitudemode", 
161:             "photo_timeinterval", "photo_distinterval"
162:         ]
163:         
164:         rows = []
165:         for wp in mission.waypoints:
166:             row = {
167:                 "latitude": wp.lat,
168:                 "longitude": wp.lon,
169:                 "altitude(m)": wp.alt,
170:                 "heading(deg)": wp.heading,
171:                 "curvesize(m)": wp.curve_size,
172:                 "rotationdir": 0, 
173:                 "gimbalmode": 0, 
174:                 "gimbalpitchangle": wp.gimbal_pitch,
175:                 "altitudemode": 1 if wp.alt_mode == AltitudeMode.TERRAIN else 0, 
176:                 "speed(m/s)": wp.speed,
177:                 "poi_latitude": 0, "poi_longitude": 0, "poi_altitude(m)": 0, "poi_altitudemode": 0,
178:                 "photo_timeinterval": -1,
179:                 "photo_distinterval": mission.photo_interval_dist if mission.photo_interval_dist > 0 else -1
180:             }
181:             
182:             for i in range(1, 16):
183:                 row[f"actiontype{i}"] = -1
184:                 row[f"actionparam{i}"] = 0
185:                 
186:             rows.append(row)
187: 
188:         with open(filepath, 'w', newline='') as f:
189:             writer = csv.DictWriter(f, fieldnames=headers)
190:             writer.writeheader()
191:             for row in rows:
192:                 writer.writerow(row)

(End of file - total 192 lines)
</content>
```

**Tool: read**

**Input:**
```json
{
  "filePath": "C:\\Users\\vm\\AppData\\Roaming\\QGIS\\QGIS3\\profiles\\default\\python\\plugins\\UAVMissionPlanner\\survey_math.py"
}
```

**Output:**
```
<path>C:\Users\vm\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins\UAVMissionPlanner\survey_math.py</path>
<type>file</type>
<content>1: from qgis.core import (
2:     QgsGeometry,
3:     QgsPointXY,
4:     QgsCoordinateReferenceSystem,
5:     QgsCoordinateTransform,
6:     QgsProject
7: )
8: from .mission_logic import MissionWaypoint, AltitudeMode
9: import math
10: 
11: 
12: class SurveyMath:
13:     @staticmethod
14:     def calculate_spacings(camera, altitude, overlap_side, overlap_front):
15:         fp_w, fp_h = camera.calculate_footprint(altitude)
16:         spacing_side = fp_w * (1 - (overlap_side / 100.0))
17:         spacing_front = fp_h * (1 - (overlap_front / 100.0))
18:         return spacing_side, spacing_front
19: 
20:     @staticmethod
21:     def _calculate_transects(polygon_geom, angle_deg, flight_altitude, overlap_side, overlap_front, camera, dem_provider=None, project=None, use_bbox=False):
22:         if not polygon_geom or polygon_geom.isEmpty():
23:             return []
24: 
25:         source_crs = None
26:         if not source_crs or not source_crs.isValid():
27:             source_crs = QgsProject.instance().crs()
28:         if not source_crs or not source_crs.isValid():
29:             source_crs = QgsCoordinateReferenceSystem("EPSG:4326")
30: 
31:         centroid = polygon_geom.centroid()
32:         if centroid.isEmpty():
33:             return []
34:             
35:         centroid_pt = centroid.asPoint()
36:         lon, lat = centroid_pt.x(), centroid_pt.y()
37:         
38:         if lat >= 0:
39:             zone = int((lon + 180) / 6) + 1
40:             epsg = 32600 + zone
41:         else:
42:             zone = int((lon + 180) / 6) + 1
43:             epsg = 32700 + zone
44:         
45:         calc_crs_auth = f"EPSG:{epsg}"
46:         calc_crs = QgsCoordinateReferenceSystem(calc_crs_auth)
47: 
48:         polygon_metric = polygon_geom
49:         if source_crs.authid() != calc_crs_auth:
50:             transform = QgsCoordinateTransform(source_crs, calc_crs, QgsProject.instance())
51:             polygon_metric = QgsGeometry(polygon_geom)
52:             polygon_metric.transform(transform)
53: 
54:         if not polygon_metric.isGeosValid():
55:             polygon_metric = polygon_metric.makeValid()
56: 
57:         if polygon_metric.isEmpty():
58:             return []
59: 
60:         bbox = polygon_metric.boundingBox()
61:         x_min, x_max = bbox.xMinimum(), bbox.xMaximum()
62:         y_min, y_max = bbox.yMinimum(), bbox.yMaximum()
63: 
64:         spacing_side, spacing_front = SurveyMath.calculate_spacings(camera, flight_altitude, overlap_side, overlap_front)
65:         if spacing_side <= 0 or spacing_front <= 0:
66:             return []
67: 
68:         angle_rad = math.radians(angle_deg)
69:         cos_a = math.cos(angle_rad)
70:         sin_a = math.sin(angle_rad)
71: 
72:         diag = math.sqrt((x_max - x_min)**2 + (y_max - y_min)**2)
73: 
74:         waypoints = []
75: 
76:         perp_cos_a = -sin_a
77:         perp_sin_a = cos_a
78: 
79:         n_transects = int(diag / spacing_side) + 2
80: 
81:         if source_crs.authid() != calc_crs_auth:
82:             back_transform = QgsCoordinateTransform(calc_crs, source_crs, QgsProject.instance())
83:         else:
84:             back_transform = None
85: 
86:         # Mission Planner island detection - process each polygon part separately
87:         if polygon_metric.isMultipart():
88:             parts = polygon_metric.asMultiPolygon()
89:             if not parts:
90:                 return []
91:             
92:             # Sort parts by area (largest first) to avoid island issues
93:             parts_sorted = sorted(parts, key=lambda part: abs(QgsGeometry.fromPolygonXY(part).area()), reverse=True)
94:             
95:             for part in parts_sorted:
96:                 part_geom = QgsGeometry.fromPolygonXY(part)
97:                 if part_geom.isEmpty():
98:                     continue
99:                     
100:                 part_bbox = part_geom.boundingBox()
101:                 part_x_min, part_x_max = part_bbox.xMinimum(), part_bbox.xMaximum()
102:                 part_y_min, part_y_max = part_bbox.yMinimum(), part_bbox.yMaximum()
103:                 
104:                 part_diag = math.sqrt((part_x_max - part_x_min)**2 + (part_y_max - part_y_min)**2)
105:                 part_n_transects = int(part_diag / spacing_side) + 2
106:                 
107:                 for i in range(part_n_transects):
108:                     offset = (i - part_n_transects // 2) * spacing_side
109:                     offset_x = offset * perp_cos_a
110:                     offset_y = offset * perp_sin_a
111: 
112:                     p1_x = part_x_min - part_diag * cos_a + offset_x
113:                     p1_y = part_y_min - part_diag * sin_a + offset_y
114:                     p2_x = part_x_max + part_diag * cos_a + offset_x
115:                     p2_y = part_y_max + part_diag * sin_a + offset_y
116: 
117:                     line = QgsGeometry.fromPolylineXY([
118:                         QgsPointXY(p1_x, p1_y),
119:                         QgsPointXY(p2_x, p2_y)
120:                     ])
121: 
122:                     if not part_geom.intersects(line):
123:                         continue
124: 
125:                     intersection = part_geom.intersection(line)
126:                     if intersection.isEmpty():
127:                         continue
128: 
129:                     if intersection.isMultipart():
130:                         parts = intersection.asMultiPolyline()
131:                         if not parts:
132:                             continue
133:                         points = max(parts, key=len)
134:                     else:
135:                         points = intersection.asPolyline()
136: 
137:                     if len(points) < 2:
138:                         continue
139: 
140:                     transect_line = QgsGeometry.fromPolylineXY(points)
141:                     total_length = transect_line.length()
142:                     if total_length <= 0:
143:                         continue
144: 
145:                     n_points = int(total_length / spacing_front) + 1
146: 
147:                     for j in range(n_points):
148:                         dist = j * spacing_front
149:                         if dist > total_length:
150:                             break
151: 
152:                         pt_geom = transect_line.interpolate(dist)
153:                         if pt_geom.isEmpty():
154:                             continue
155: 
156:                         pt = pt_geom.asPoint()
157: 
158:                         if back_transform:
159:                             transformed_pt = back_transform.transform(QgsPointXY(pt.x(), pt.y()))
160:                             lon = transformed_pt.x()
161:                             lat = transformed_pt.y()
162:                         else:
163:                             lon = pt.x()
164:                             lat = pt.y()
165: 
166:                         wp = MissionWaypoint(lat, lon, flight_altitude, AltitudeMode.RELATIVE)
167:                         waypoints.append(wp)
168:         else:
169:             # Single polygon case
170:             for i in range(n_transects):
171:                 offset = (i - n_transects // 2) * spacing_side
172:                 offset_x = offset * perp_cos_a
173:                 offset_y = offset * perp_sin_a
174: 
175:                 p1_x = x_min - diag * cos_a + offset_x
176:                 p1_y = y_min - diag * sin_a + offset_y
177:                 p2_x = x_max + diag * cos_a + offset_x
178:                 p2_y = y_max + diag * sin_a + offset_y
179: 
180:                 line = QgsGeometry.fromPolylineXY([
181:                     QgsPointXY(p1_x, p1_y),
182:                     QgsPointXY(p2_x, p2_y)
183:                 ])
184: 
185:                 if not polygon_metric.intersects(line):
186:                     continue
187: 
188:                 intersection = polygon_metric.intersection(line)
189:                 if intersection.isEmpty():
190:                     continue
191: 
192:                 if intersection.isMultipart():
193:                     parts = intersection.asMultiPolyline()
194:                     if not parts:
195:                         continue
196:                     points = max(parts, key=len)
197:                 else:
198:                     points = intersection.asPolyline()
199: 
200:                 if len(points) < 2:
201:                     continue
202: 
203:                 transect_line = QgsGeometry.fromPolylineXY(points)
204:                 total_length = transect_line.length()
205:                 if total_length <= 0:
206:                     continue
207: 
208:                 n_points = int(total_length / spacing_front) + 1
209: 
210:                 for j in range(n_points):
211:                     dist = j * spacing_front
212:                     if dist > total_length:
213:                         break
214: 
215:                     pt_geom = transect_line.interpolate(dist)
216:                     if pt_geom.isEmpty():
217:                         continue
218: 
219:                     pt = pt_geom.asPoint()
220: 
221:                     if back_transform:
222:                         transformed_pt = back_transform.transform(QgsPointXY(pt.x(), pt.y()))
223:                         lon = transformed_pt.x()
224:                         lat = transformed_pt.y()
225:                     else:
226:                         lon = pt.x()
227:                         lat = pt.y()
228: 
229:                     wp = MissionWaypoint(lat, lon, flight_altitude, AltitudeMode.RELATIVE)
230:                     waypoints.append(wp)
231: 
232:         return waypoints
233: 
234:     @staticmethod
235:     def generate_grid(polygon_geom, angle_deg, flight_altitude, overlap_side, overlap_front, camera, dem_provider=None, project=None,
236:                       double_grid=False, use_bbox=False, add_perimeter=False):
237:         wps = []
238: 
239:         wps.extend(SurveyMath._calculate_transects(
240:             polygon_geom, angle_deg, flight_altitude, overlap_side, overlap_front, camera, dem_provider, project, use_bbox
241:         ))
242: 
243:         if double_grid:
244:             angle_2 = angle_deg + 90
245:             wps.extend(SurveyMath._calculate_transects(
246:                 polygon_geom, angle_2, flight_altitude, overlap_side, overlap_front, camera, dem_provider, project, use_bbox
247:             ))
248: 
249:         return wps

(End of file - total 249 lines)
</content>
```

---

## Assistant (Build · glm-5-free · 7.9s)

_Thinking:_

Let me continue reading the other files to get a complete picture of the project.

**Tool: read**

**Input:**
```json
{
  "filePath": "C:\\Users\\vm\\AppData\\Roaming\\QGIS\\QGIS3\\profiles\\default\\python\\plugins\\UAVMissionPlanner\\uav_mission_planner_dock.py"
}
```

**Output:**
```
<path>C:\Users\vm\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins\UAVMissionPlanner\uav_mission_planner_dock.py</path>
<type>file</type>
<content>1: import os
2: import json
3: import xml.etree.ElementTree as ET
4: from qgis.PyQt.QtWidgets import (
5:     QDockWidget, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
6:     QTableWidget, QTableWidgetItem, QMessageBox, QFileDialog, QTabWidget,
7:     QGroupBox, QFormLayout, QDoubleSpinBox, QSpinBox, QComboBox, QLabel,
8:     QSizePolicy, QScrollArea, QHeaderView, QToolButton, QMenu, QAction, QSpacerItem,
9:     QCheckBox
10: )
11: from qgis.PyQt.QtCore import Qt
12: from qgis.PyQt.QtGui import QColor
13: from qgis.gui import QgsRubberBand 
14: from qgis.core import (
15:     QgsProject, QgsCoordinateReferenceSystem, QgsCoordinateTransform,
16:     QgsPointXY, QgsRasterLayer, QgsGeometry, QgsWkbTypes, QgsMapLayer,
17:     QgsVectorLayer, QgsFeature, QgsField
18: )
19: from qgis.PyQt.QtCore import QVariant
20: from .mission_logic import Mission, MissionWaypoint, ArduPilotExporter, LitchiExporter, AltitudeMode, CameraSpecs
21: from .uav_map_tool import UAVAddWaypointTool
22: from .uav_polygon_tool import UAVPolygonTool
23: from .survey_math import SurveyMath
24: 
25: class UAVMissionPlannerDockWidget(QDockWidget):
26:     def __init__(self, iface, parent=None):
27:         super(UAVMissionPlannerDockWidget, self).__init__(parent)
28:         self.iface = iface
29:         self.mission = Mission()
30:         self.survey_geom = None
31:         self.cameras = [] 
32:         
33:         self.setWindowTitle("UAV Mission Planner")
34:         self.setMinimumWidth(350)
35: 
36:         # Persistent RubberBand for the Survey Area
37:         self.area_rubberband = QgsRubberBand(self.iface.mapCanvas(), QgsWkbTypes.PolygonGeometry)
38:         self.area_rubberband.setColor(QColor(0, 0, 255, 60))
39:         self.area_rubberband.setStrokeColor(QColor(0, 0, 255, 200))
40:         self.area_rubberband.setWidth(2)
41:         
42:         # Main Container
43:         self.main_widget = QWidget()
44:         self.setWidget(self.main_widget)
45:         self.main_layout = QVBoxLayout(self.main_widget)
46:         self.main_layout.setContentsMargins(0, 0, 0, 0)
47:         
48:         # Tabs
49:         self.tabs = QTabWidget()
50:         self.main_layout.addWidget(self.tabs)
51:         
52:         # --- TAB 1: Planning ---
53:         self.tab_planning = QWidget()
54:         self.tabs.addTab(self.tab_planning, "Planning")
55:         self.init_planning_tab()
56:         
57:         # --- TAB 2: Export ---
58:         self.tab_export = QWidget()
59:         self.tabs.addTab(self.tab_export, "Export")
60:         self.init_export_tab()
61:         
62:         # Tools
63:         self.tool_poly = UAVPolygonTool(self.iface.mapCanvas())
64:         self.tool_poly.polygonCreated.connect(self.on_polygon_created)
65:         
66:         # Initial Update
67:         self.update_info()
68: 
69:     def init_planning_tab(self):
70:         outer_layout = QVBoxLayout(self.tab_planning)
71:         outer_layout.setContentsMargins(0, 0, 0, 0)
72:         
73:         # Top Toolbar / Header
74:         header_widget = QWidget()
75:         header_layout = QHBoxLayout(header_widget)
76:         header_layout.setContentsMargins(5, 5, 5, 5)
77:         
78:         lbl_title = QLabel("<b>Mission Settings</b>")
79:         header_layout.addWidget(lbl_title)
80:         
81:         header_layout.addStretch()
82:         
83:         # Hamburger Menu Button
84:         self.btn_menu = QToolButton()
85:         self.btn_menu.setText("☰") 
86:         self.btn_menu.setToolTip("Project Menu")
87:         self.btn_menu.setPopupMode(QToolButton.InstantPopup)
88:         
89:         # Menu Actions
90:         self.menu_project = QMenu(self.btn_menu)
91:         
92:         action_load = QAction("Load Project", self.menu_project)
93:         action_load.triggered.connect(self.load_project)
94:         self.menu_project.addAction(action_load)
95:         
96:         action_save = QAction("Save Project", self.menu_project)
97:         action_save.triggered.connect(self.save_project)
98:         self.menu_project.addAction(action_save)
99:         
100:         self.btn_menu.setMenu(self.menu_project)
101:         header_layout.addWidget(self.btn_menu)
102:         
103:         outer_layout.addWidget(header_widget)
104: 
105:         # 2. Mission Type Controls (Moved Above Tabs)
106:         mission_type_grp = QGroupBox("Mission Type")
107:         mission_type_layout = QFormLayout()
108: 
109:         self.combo_mission_type = QComboBox()
110:         self.combo_mission_type.addItem("Standard Grid (Polygon)", "standard")
111:         self.combo_mission_type.addItem("Simple Grid (Bounding Box)", "bbox")
112:         self.combo_mission_type.addItem("Double Grid (Cross Hatch)", "double")
113:         mission_type_layout.addRow("Type:", self.combo_mission_type)
114: 
115:         mission_type_grp.setLayout(mission_type_layout)
116:         outer_layout.addWidget(mission_type_grp)
117: 
118:         # 3. Scroll Area for Parameters
119:         scroll = QScrollArea()
120:         scroll.setWidgetResizable(True)
121:         scroll.setFrameShape(0)
122:         content = QWidget()
123:         scroll.setWidget(content)
124:         outer_layout.addWidget(scroll)
125: 
126:         layout = QVBoxLayout(content)
127: 
128:         # 4. Sub-Tabs for Camera / Flight
129:         self.tabs_settings = QTabWidget()
130:         layout.addWidget(self.tabs_settings)
131:         
132:         # --- Tab: Camera ---
133:         tab_camera = QWidget()
134:         self.tabs_settings.addTab(tab_camera, "Camera")
135:         layout_cam = QVBoxLayout(tab_camera)
136:         
137:         # Camera Settings
138:         self.grp_cam = QGroupBox("Camera / Sensor")
139:         form_cam = QFormLayout()
140:         
141:         self.combo_camera = QComboBox()
142:         form_cam.addRow("Select Camera:", self.combo_camera)
143:         
144:         self.spin_sensor_w = QDoubleSpinBox()
145:         self.spin_sensor_w.setValue(13.2)
146:         form_cam.addRow("Sensor W (mm):", self.spin_sensor_w)
147:         
148:         self.spin_sensor_h = QDoubleSpinBox()
149:         self.spin_sensor_h.setValue(8.8)
150:         form_cam.addRow("Sensor H (mm):", self.spin_sensor_h)
151:         
152:         self.spin_focal = QDoubleSpinBox()
153:         self.spin_focal.setValue(8.8)
154:         form_cam.addRow("Focal Len (mm):", self.spin_focal)
155:         
156:         self.spin_img_w = QSpinBox()
157:         self.spin_img_w.setRange(0, 10000)
158:         self.spin_img_w.setValue(5472)
159:         form_cam.addRow("Image W (px):", self.spin_img_w)
160:         
161:         self.spin_img_h = QSpinBox()
162:         self.spin_img_h.setRange(0, 10000)
163:         self.spin_img_h.setValue(3648)
164:         form_cam.addRow("Image H (px):", self.spin_img_h)
165:         
166:         self.grp_cam.setLayout(form_cam)
167:         layout_cam.addWidget(self.grp_cam)
168:         layout_cam.addStretch() 
169:         
170:         # --- Tab: Flight ---
171:         tab_flight = QWidget()
172:         self.tabs_settings.addTab(tab_flight, "Flight")
173:         layout_flight = QVBoxLayout(tab_flight)
174:         
175:         # Flight Settings
176:         self.grp_flight = QGroupBox("Flight Parameters")
177:         form_flight = QFormLayout()
178:         
179:         self.spin_alt = QDoubleSpinBox()
180:         self.spin_alt.setRange(10, 500)
181:         self.spin_alt.setValue(50)
182:         form_flight.addRow("Altitude (m):", self.spin_alt)
183:         
184:         self.spin_overlap_side = QSpinBox()
185:         self.spin_overlap_side.setRange(0, 99)
186:         self.spin_overlap_side.setValue(70)
187:         form_flight.addRow("Side Overlap (%):", self.spin_overlap_side)
188:         
189:         self.spin_overlap_front = QSpinBox()
190:         self.spin_overlap_front.setRange(0, 99)
191:         self.spin_overlap_front.setValue(70)
192:         form_flight.addRow("Front Overlap (%):", self.spin_overlap_front)
193: 
194:         self.spin_angle = QSpinBox()
195:         self.spin_angle.setRange(0, 360)
196:         self.spin_angle.setValue(0)
197:         form_flight.addRow("Grid Angle:", self.spin_angle)
198:         
199:         self.combo_dem = QComboBox()
200:         self.combo_dem.addItem("None (Flat)", None)
201:         self.populate_dem_layers()
202:         form_flight.addRow("DEM Layer:", self.combo_dem)
203:         
204:         self.grp_flight.setLayout(form_flight)
205:         layout_flight.addWidget(self.grp_flight)
206:         layout_flight.addStretch() 
207:         
208:         # --- Bottom Area (Info & Actions) ---
209:         bottom_widget = QWidget()
210:         bottom_layout = QVBoxLayout(bottom_widget)
211:         bottom_layout.setContentsMargins(5, 5, 5, 5)
212:         
213:         # Info
214:         self.lbl_info = QLabel("GSD: N/A")
215:         bottom_layout.addWidget(self.lbl_info)
216:         
217:         # Actions
218:         draw_row = QHBoxLayout()
219:         self.btn_draw_area = QPushButton("Draw Area")
220:         self.btn_draw_area.setToolTip("Click to draw survey area on map")
221:         self.btn_draw_area.clicked.connect(self.start_drawing_area)
222:         draw_row.addWidget(self.btn_draw_area)
223:         
224:         self.btn_from_layer = QPushButton("From Selection")
225:         self.btn_from_layer.setToolTip("Use selected polygon from active layer")
226:         self.btn_from_layer.clicked.connect(self.set_area_from_layer)
227:         draw_row.addWidget(self.btn_from_layer)
228:         
229:         self.btn_clear_area = QPushButton("Clear")
230:         self.btn_clear_area.clicked.connect(self.clear_survey_area)
231:         self.btn_clear_area.setMaximumWidth(50)
232:         draw_row.addWidget(self.btn_clear_area)
233:         
234:         bottom_layout.addLayout(draw_row)
235:         
236:         self.btn_gen_grid = QPushButton("Generate Mission")
237:         self.btn_gen_grid.clicked.connect(self.generate_grid)
238:         bottom_layout.addWidget(self.btn_gen_grid)
239:         
240:         outer_layout.addWidget(bottom_widget)
241: 
242:         # Connect signals
243:         self.spin_alt.valueChanged.connect(self.update_info)
244:         self.spin_focal.valueChanged.connect(self.update_info)
245:         self.spin_overlap_front.valueChanged.connect(self.update_info)
246:         self.spin_sensor_w.valueChanged.connect(self.update_info)
247:         self.spin_sensor_h.valueChanged.connect(self.update_info)
248:         self.combo_camera.currentIndexChanged.connect(self.on_camera_changed)
249:         
250:         self.load_cameras()
251: 
252:     def save_project(self):
253:         filename, _ = QFileDialog.getSaveFileName(self, "Save Project", "", "JSON Files (*.json)")
254:         if not filename:
255:             return
256:             
257:         data = {
258:             "camera": {
259:                 "sensor_w": self.spin_sensor_w.value(),
260:                 "sensor_h": self.spin_sensor_h.value(),
261:                 "focal": self.spin_focal.value(),
262:                 "img_w": self.spin_img_w.value(),
263:                 "img_h": self.spin_img_h.value(),
264:                 "index": self.combo_camera.currentIndex()
265:             },
266:             "flight": {
267:                 "altitude": self.spin_alt.value(),
268:                 "overlap_side": self.spin_overlap_side.value(),
269:                 "overlap_front": self.spin_overlap_front.value(),
270:                 "angle": self.spin_angle.value(),
271:                 "dem_index": self.combo_dem.currentIndex(),
272:                 "mission_type_idx": self.combo_mission_type.currentIndex()
273:             }
274:         }
275:         
276:         if self.survey_geom:
277:             data["survey_geom_wkt"] = self.survey_geom.asWkt()
278:             
279:         try:
280:             with open(filename, 'w') as f:
281:                 json.dump(data, f, indent=4)
282:             QMessageBox.information(self, "Saved", "Project saved successfully.")
283:         except Exception as e:
284:             QMessageBox.critical(self, "Error", f"Could not save project: {str(e)}")
285: 
286:     def load_project(self):
287:         filename, _ = QFileDialog.getOpenFileName(self, "Load Project", "", "JSON Files (*.json)")
288:         if not filename:
289:             return
290:             
291:         try:
292:             with open(filename, 'r') as f:
293:                 data = json.load(f)
294:             
295:             # Restore Camera
296:             cam = data.get("camera", {})
297:             self.spin_sensor_w.setValue(cam.get("sensor_w", 13.2))
298:             self.spin_sensor_h.setValue(cam.get("sensor_h", 8.8))
299:             self.spin_focal.setValue(cam.get("focal", 8.8))
300:             self.spin_img_w.setValue(cam.get("img_w", 5472))
301:             self.spin_img_h.setValue(cam.get("img_h", 3648))
302:             if "index" in cam and cam["index"] < self.combo_camera.count():
303:                 self.combo_camera.setCurrentIndex(cam["index"])
304:                 
305:             # Restore Flight
306:             flight = data.get("flight", {})
307:             self.spin_alt.setValue(flight.get("altitude", 50))
308:             self.spin_overlap_side.setValue(flight.get("overlap_side", 70))
309:             self.spin_overlap_front.setValue(flight.get("overlap_front", 70))
310:             self.spin_angle.setValue(flight.get("angle", 0))
311:             if "dem_index" in flight and flight["dem_index"] < self.combo_dem.count():
312:                 self.combo_dem.setCurrentIndex(flight["dem_index"])
313:                 
314:             # Restore Mission Type Dropdown
315:             if "mission_type_idx" in flight and flight["mission_type_idx"] < self.combo_mission_type.count():
316:                 self.combo_mission_type.setCurrentIndex(flight["mission_type_idx"])
317:             # Fallback for old save files using booleans (optional but good practice)
318:             elif "cross_grid" in flight and flight["cross_grid"]:
319:                 self.combo_mission_type.setCurrentIndex(2) # Double
320:             elif "bbox" in flight and flight["bbox"]:
321:                 self.combo_mission_type.setCurrentIndex(1) # BBox
322:                 
323:             # Restore Geometry
324:             wkt = data.get("survey_geom_wkt")
325:             if wkt:
326:                 geom = QgsGeometry.fromWkt(wkt)
327:                 self.on_polygon_created(geom) # Reuse layer creation logic
328:             else:
329:                 self.clear_survey_area()
330:                 
331:             QMessageBox.information(self, "Loaded", "Project loaded successfully.")
332:             
333:         except Exception as e:
334:             QMessageBox.critical(self, "Error", f"Could not load project: {str(e)}")
335: 
336:     def load_cameras(self):
337:         xml_path = os.path.join(os.path.dirname(__file__), 'cameras.xml')
338:         if not os.path.exists(xml_path):
339:             return
340:         try:
341:             tree = ET.parse(xml_path)
342:             root = tree.getroot()
343:             self.cameras = []
344:             for cam_elem in root.findall('Camera'):
345:                 name = cam_elem.find('name').text
346:                 def get_float(tag):
347:                     elem = cam_elem.find(tag)
348:                     return float(elem.text) if (elem is not None and elem.text) else 0.0
349:                 def get_int(tag):
350:                     elem = cam_elem.find(tag)
351:                     return int(float(elem.text)) if (elem is not None and elem.text) else 0
352:                 focal = get_float('flen')
353:                 img_w = get_int('imgw')
354:                 img_h = get_int('imgh')
355:                 sen_w = get_float('senw')
356:                 sen_h = get_float('senh')
357:                 cam = CameraSpecs(name, sen_w, sen_h, focal, img_w, img_h)
358:                 self.cameras.append(cam)
359:             self.combo_camera.clear()
360:             for cam in self.cameras:
361:                 self.combo_camera.addItem(cam.name, cam)
362:         except Exception as e:
363:             print(f"Error loading cameras: {e}")
364: 
365:     def on_camera_changed(self, index):
366:         if index < 0 or index >= len(self.cameras): return
367:         cam = self.combo_camera.currentData()
368:         if cam:
369:             self.spin_sensor_w.blockSignals(True)
370:             self.spin_sensor_h.blockSignals(True)
371:             self.spin_focal.blockSignals(True)
372:             self.spin_img_w.blockSignals(True)
373:             self.spin_img_h.blockSignals(True)
374:             self.spin_sensor_w.setValue(cam.sensor_width)
375:             self.spin_sensor_h.setValue(cam.sensor_height)
376:             self.spin_focal.setValue(cam.focal_length)
377:             self.spin_img_w.setValue(cam.image_width)
378:             self.spin_img_h.setValue(cam.image_height)
379:             self.spin_sensor_w.blockSignals(False)
380:             self.spin_sensor_h.blockSignals(False)
381:             self.spin_focal.blockSignals(False)
382:             self.spin_img_w.blockSignals(False)
383:             self.spin_img_h.blockSignals(False)
384:             self.update_info()
385: 
386:     def init_export_tab(self):
387:         layout = QVBoxLayout(self.tab_export)
388: 
389:         # 1. Header with Hamburger Menu
390:         header_widget = QWidget()
391:         header_layout = QHBoxLayout(header_widget)
392:         header_layout.setContentsMargins(5, 5, 5, 5)
393: 
394:         lbl_title = QLabel("<b>Mission Review</b>")
395:         header_layout.addWidget(lbl_title)
396: 
397:         header_layout.addStretch()
398: 
399:         self.btn_export_menu = QToolButton()
400:         self.btn_export_menu.setText("☰")
401:         self.btn_export_menu.setToolTip("Export mission to ArduPilot or Litchi formats")
402:         self.btn_export_menu.setPopupMode(QToolButton.InstantPopup)
403: 
404:         self.menu_export = QMenu(self.btn_export_menu)
405:         action_ardu = QAction("Export ArduPilot (.plan)", self.menu_export)
406:         action_ardu.triggered.connect(self.export_ardupilot)
407:         self.menu_export.addAction(action_ardu)
408: 
409:         action_litchi = QAction("Export Litchi (.csv)", self.menu_export)
410:         action_litchi.triggered.connect(self.export_litchi)
411:         self.menu_export.addAction(action_litchi)
412: 
413:         self.btn_export_menu.setMenu(self.menu_export)
414:         header_layout.addWidget(self.btn_export_menu)
415: 
416:         layout.addWidget(header_widget)
417: 
418:         # 2. Table
419:         self.table = QTableWidget()
420:         self.table.setColumnCount(3)
421:         self.table.setHorizontalHeaderLabels(["Lat", "Lon", "Alt"])
422:         header = self.table.horizontalHeader()
423:         header.setSectionResizeMode(QHeaderView.Stretch)
424:         layout.addWidget(self.table)
425: 
426:         # 3. Stats
427:         self.lbl_stats = QLabel("No mission generated.")
428:         layout.addWidget(self.lbl_stats)
429: 
430:     def populate_dem_layers(self):
431:         project = QgsProject.instance()
432:         if not project: return
433:         layers = project.mapLayers().values()
434:         for layer in layers:
435:             if isinstance(layer, QgsRasterLayer):
436:                 self.combo_dem.addItem(layer.name(), layer)
437: 
438:     def get_camera(self):
439:         return CameraSpecs(
440:             sensor_width_mm=self.spin_sensor_w.value(),
441:             sensor_height_mm=self.spin_sensor_h.value(),
442:             focal_length_mm=self.spin_focal.value(),
443:             image_width_px=self.spin_img_w.value(),
444:             image_height_px=self.spin_img_h.value()
445:         )
446: 
447:     def update_info(self):
448:         cam = self.get_camera()
449:         alt = self.spin_alt.value()
450:         gsd = cam.calculate_gsd(alt)
451:         fp_w, fp_h = cam.calculate_footprint(alt)
452:         overlap_f = self.spin_overlap_front.value()
453:         spacing_front = fp_h * (1 - (overlap_f / 100.0))
454:         self.lbl_info.setText(
455:             f"GSD: {gsd:.2f} cm/px\n"
456:             f"Footprint: {fp_w:.1f}x{fp_h:.1f}m\n"
457:             f"Trigger Dist: {spacing_front:.1f}m"
458:         )
459: 
460:     def start_drawing_area(self):
461:         self.tool_poly.reset()
462:         self.iface.mapCanvas().setMapTool(self.tool_poly)
463:         
464:     def set_area_from_layer(self):
465:         layer = self.iface.activeLayer()
466:         if not layer:
467:             QMessageBox.warning(self, "Error", "No active layer selected.")
468:             return
469:         
470:         if layer.type() != QgsMapLayer.VectorLayer or layer.geometryType() != QgsWkbTypes.PolygonGeometry:
471:             QMessageBox.warning(self, "Error", "Active layer must be a Polygon vector layer.")
472:             return
473:         
474:         selection = layer.selectedFeatures()
475:         if len(selection) != 1:
476:             QMessageBox.warning(self, "Error", "Please select exactly one polygon feature.")
477:             return
478:             
479:         feat = selection[0]
480:         geom = feat.geometry()
481:         
482:         target_crs = self.iface.mapCanvas().mapSettings().destinationCrs()
483:         if layer.crs() != target_crs:
484:             ct = QgsCoordinateTransform(layer.crs(), target_crs, QgsProject.instance())
485:             geom.transform(ct)
486:             
487:         self.on_polygon_created(geom)
488:         
489:     def clear_survey_area(self):
490:         self.survey_geom = None
491:         self.area_rubberband.reset() 
492:         self.tool_poly.reset()
493:         self.iface.mapCanvas().unsetMapTool(self.tool_poly)
494:         
495:         # Also clear the scratch layer if it exists
496:         project = QgsProject.instance()
497:         layers = project.mapLayersByName("UAV Survey Area")
498:         if layers:
499:             layer = layers[0]
500:             layer.startEditing()
501:             layer.deleteFeatures([f.id() for f in layer.getFeatures()])
502:             layer.commitChanges()
503:             layer.triggerRepaint()
504:             
505:         QMessageBox.information(self, "Cleared", "Survey area cleared.")
506:         
507:     def on_polygon_created(self, geom):
508:         self.survey_geom = QgsGeometry(geom)
509:         
510:         # Update/Create Layer
511:         project = QgsProject.instance()
512:         layer_name = "UAV Survey Area"
513:         layers = project.mapLayersByName(layer_name)
514:         layer = None
515:         
516:         if layers:
517:             layer = layers[0]
518:         else:
519:             crs = self.iface.mapCanvas().mapSettings().destinationCrs().authid()
520:             layer = QgsVectorLayer(f"Polygon?crs={crs}", layer_name, "memory")
521:             project.addMapLayer(layer)
522:             
523:         layer.startEditing()
524:         layer.deleteFeatures([f.id() for f in layer.getFeatures()]) 
525:         f = QgsFeature()
526:         f.setGeometry(self.survey_geom)
527:         layer.addFeature(f)
528:         layer.commitChanges()
529:         layer.updateExtents()
530:         layer.triggerRepaint()
531:         
532:         self.area_rubberband.reset() 
533:         self.iface.mapCanvas().unsetMapTool(self.tool_poly)
534:         self.tool_poly.reset()
535:         self.iface.setActiveLayer(layer)
536: 
537:     def generate_grid(self):
538:         if not self.survey_geom:
539:             QMessageBox.warning(self, "Error", "Draw or Select survey area first.")
540:             return
541: 
542:         # Handle multipart
543:         if self.survey_geom.isMultipart():
544:             parts = self.survey_geom.asGeometryCollection()
545:             if parts:
546:                 self.survey_geom = parts[0]  # Use first part
547:             else:
548:                 QMessageBox.warning(self, "Error", "Survey area has no valid parts.")
549:                 return
550: 
551:         # Check geometry validity
552:         if not self.survey_geom.isGeosValid():
553:             QMessageBox.warning(self, "Error", "Survey area geometry is invalid. Please redraw or select a valid polygon.")
554:             return
555: 
556:         # Check CRS
557:         canvas_crs = self.iface.mapCanvas().mapSettings().destinationCrs()
558:         if canvas_crs.isGeographic():
559:             QMessageBox.warning(self, "Warning", "Using Geographic CRS. Consider projecting to a suitable UTM zone for accurate calculations.")
560:         elif not canvas_crs.isValid():
561:             QMessageBox.warning(self, "Error", "Canvas CRS is invalid.")
562:             return
563: 
564:         cam = self.get_camera()
565:         alt = self.spin_alt.value()
566:         angle = self.spin_angle.value()
567:         ov_side = self.spin_overlap_side.value()
568:         ov_front = self.spin_overlap_front.value()
569:         dem_layer = self.combo_dem.currentData()
570:         dem_provider = dem_layer.dataProvider() if dem_layer else None
571: 
572:         # Determine Grid Flags from Dropdown
573:         m_type = self.combo_mission_type.currentData()
574: 
575:         double_grid = (m_type == "double")
576:         use_bbox = (m_type == "bbox")
577:         # Standard Grid: double=False, bbox=False
578: 
579:         peri = False
580: 
581:         try:
582:             spacing_side, spacing_front = SurveyMath.calculate_spacings(cam, alt, ov_side, ov_front)
583:             self.mission.photo_interval_dist = spacing_front
584: 
585:             waypoints = SurveyMath.generate_grid(
586:                 self.survey_geom, angle, alt, ov_side, ov_front, cam,
587:                 dem_provider, QgsProject,
588:                 double_grid=double_grid, use_bbox=use_bbox, add_perimeter=peri
589:             )
590:             if not waypoints:
591:                 QMessageBox.warning(self, "Error", "No waypoints generated.")
592:                 return
593:         except Exception as e:
594:             QMessageBox.critical(self, "Error", f"Failed to generate grid: {str(e)}")
595:             return
596:         self.mission.waypoints = waypoints
597: 
598:         # Create Waypoints Layer
599:         project = QgsProject.instance()
600:         canvas_crs = self.iface.mapCanvas().mapSettings().destinationCrs().authid()
601:         layer_name = "UAV Waypoints"
602:         layers = project.mapLayersByName(layer_name)
603:         layer = None
604: 
605:         if layers:
606:             layer = layers[0]
607:         else:
608:             layer = QgsVectorLayer(f"Point?crs={canvas_crs}", layer_name, "memory")
609: 
610:         layer.startEditing()
611:         layer.deleteFeatures([f.id() for f in layer.getFeatures()])
612: 
613:         # Ensure altitude field exists
614:         if layer.fields().indexFromName("altitude") == -1:
615:             layer.addAttribute(QgsField("altitude", QVariant.Double))
616:             # Commit and restart editing to update fields
617:             layer.commitChanges()
618:             layer.startEditing()
619: 
620:         # Transform from WGS84 to canvas CRS
621:         wgs84_crs = QgsCoordinateReferenceSystem("EPSG:4326")
622:         transform = QgsCoordinateTransform(wgs84_crs, QgsCoordinateReferenceSystem(canvas_crs), QgsProject.instance())
623: 
624:         for wp in waypoints:
625:             point_wgs = QgsPointXY(wp.lon, wp.lat)
626:             point_canvas = transform.transform(point_wgs)
627:             f = QgsFeature(layer.fields())
628:             f.setGeometry(QgsGeometry.fromPointXY(point_canvas))
629:             f.setAttribute("altitude", wp.alt)
630:             layer.addFeature(f)
631: 
632:         layer.commitChanges()
633:         layer.updateExtents()
634:         layer.triggerRepaint()
635: 
636:         if not layers:
637:             project.addMapLayer(layer)
638:             self.iface.setActiveLayer(layer)
639: 
640:         self.refresh_table()
641:         self.lbl_stats.setText(f"Waypoints: {len(waypoints)} | Interval: {spacing_front:.1f}m")
642:         self.tabs.setCurrentIndex(1)
643:         QMessageBox.information(self, "Generated", f"Mission generated with {len(waypoints)} waypoints.")
644: 
645:     def refresh_table(self):
646:         self.table.setRowCount(0)
647:         for wp in self.mission.waypoints:
648:             row = self.table.rowCount()
649:             self.table.insertRow(row)
650:             self.table.setItem(row, 0, QTableWidgetItem(f"{wp.lat:.6f}"))
651:             self.table.setItem(row, 1, QTableWidgetItem(f"{wp.lon:.6f}"))
652:             self.table.setItem(row, 2, QTableWidgetItem(f"{wp.alt:.1f}"))
653: 
654:     def export_ardupilot(self):
655:         if not self.mission.waypoints:
656:             QMessageBox.warning(self, "Error", "No mission generated to export.")
657:             return
658:         filename, _ = QFileDialog.getSaveFileName(self, "Export ArduPilot", "", "Plan Files (*.plan)")
659:         if filename:
660:             try:
661:                 ArduPilotExporter.export(self.mission, filename)
662:                 QMessageBox.information(self, "Success", "Exported to ArduPilot.")
663:             except Exception as e:
664:                 QMessageBox.critical(self, "Error", f"Failed to export ArduPilot mission: {str(e)}")
665: 
666:     def export_litchi(self):
667:         if not self.mission.waypoints:
668:             QMessageBox.warning(self, "Error", "No mission generated to export.")
669:             return
670:         filename, _ = QFileDialog.getSaveFileName(self, "Export Litchi", "", "CSV Files (*.csv)")
671:         if filename:
672:             try:
673:                 LitchiExporter.export(self.mission, filename)
674:                 QMessageBox.information(self, "Success", "Exported to Litchi.")
675:             except Exception as e:
676:                 QMessageBox.critical(self, "Error", f"Failed to export Litchi mission: {str(e)}")

(End of file - total 676 lines)
</content>
```

**Tool: read**

**Input:**
```json
{
  "filePath": "C:\\Users\\vm\\AppData\\Roaming\\QGIS\\QGIS3\\profiles\\default\\python\\plugins\\UAVMissionPlanner\\uav_polygon_tool.py"
}
```

**Output:**
```
<path>C:\Users\vm\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins\UAVMissionPlanner\uav_polygon_tool.py</path>
<type>file</type>
<content>1: import math
2: from qgis.gui import QgsMapTool, QgsRubberBand
3: from qgis.core import QgsWkbTypes, QgsPointXY, QgsGeometry
4: from qgis.PyQt.QtCore import pyqtSignal, Qt
5: from qgis.PyQt.QtGui import QColor
6: 
7: class UAVPolygonTool(QgsMapTool):
8:     polygonCreated = pyqtSignal(object) # Emits QgsGeometry
9: 
10:     def __init__(self, canvas):
11:         super().__init__(canvas)
12:         self.canvas = canvas
13:         self.points = []
14:         
15:         # Main polygon rubberband (filled)
16:         self.rubberBand = QgsRubberBand(self.canvas, QgsWkbTypes.PolygonGeometry)
17:         self.rubberBand.setColor(QColor(0, 0, 255, 60)) # Blue, semi-transparent fill
18:         self.rubberBand.setStrokeColor(QColor(0, 0, 255, 200))
19:         self.rubberBand.setWidth(2)
20:         
21:         # Temp line for mouse move feedback
22:         self.tempRubberBand = QgsRubberBand(self.canvas, QgsWkbTypes.LineGeometry)
23:         self.tempRubberBand.setColor(QColor(0, 0, 255, 200)) # Solid blue line
24:         self.tempRubberBand.setWidth(1)
25:         self.tempRubberBand.setLineStyle(Qt.DashLine)
26: 
27:     def canvasReleaseEvent(self, event):
28:         # Right Click = Finish
29:         if event.button() == Qt.RightButton:
30:             self.finishPolygon()
31:             return
32: 
33:         # Left Click = Add Point
34:         if event.button() == Qt.LeftButton:
35:             point = event.mapPoint()
36:             
37:             # Snapping to start point
38:             if len(self.points) >= 3:
39:                 try:
40:                     start_pt = self.points[0]
41:                     # Map to Pixel
42:                     m2p = self.canvas.getCoordinateTransform()
43:                     screen_start = m2p.transform(start_pt)
44:                     screen_curr = m2p.transform(point)
45:                     
46:                     dx = screen_start.x() - screen_curr.x()
47:                     dy = screen_start.y() - screen_curr.y()
48:                     dist = math.sqrt(dx*dx + dy*dy)
49:                     
50:                     if dist < 10: # 10 pixels snapping tolerance
51:                         self.finishPolygon()
52:                         return
53:                 except Exception as e:
54:                     # Fallback if transform fails
55:                     pass
56: 
57:             self.points.append(point)
58:             self.rubberBand.addPoint(point, True) 
59:             
60:             # Reset temp band for next segment
61:             self.tempRubberBand.reset()
62: 
63:     def canvasMoveEvent(self, event):
64:         if not self.points:
65:             return
66:             
67:         last_point = self.points[-1]
68:         current_point = event.mapPoint()
69:         
70:         # Visual Snapping
71:         if len(self.points) >= 3:
72:             try:
73:                 start_pt = self.points[0]
74:                 m2p = self.canvas.getCoordinateTransform()
75:                 screen_start = m2p.transform(start_pt)
76:                 screen_curr = m2p.transform(current_point)
77:                 
78:                 dx = screen_start.x() - screen_curr.x()
79:                 dy = screen_start.y() - screen_curr.y()
80:                 dist = math.sqrt(dx*dx + dy*dy)
81:                 
82:                 if dist < 10:
83:                     current_point = start_pt
84:             except:
85:                 pass
86:         
87:         self.tempRubberBand.reset()
88:         self.tempRubberBand.addPoint(last_point, False)
89:         self.tempRubberBand.addPoint(current_point, True) 
90: 
91:     def keyPressEvent(self, event):
92:         if event.key() == Qt.Key_Escape:
93:             self.reset()
94:         elif event.key() == Qt.Key_Return or event.key() == Qt.Key_Enter:
95:             self.finishPolygon()
96: 
97:     def finishPolygon(self):
98:         if len(self.points) >= 3:
99:             closed_points = self.points[:]
100:             if closed_points[0] != closed_points[-1]:
101:                 closed_points.append(closed_points[0])
102:                 
103:             geom = QgsGeometry.fromPolygonXY([closed_points])
104:             
105:             if geom and not geom.isEmpty():
106:                 self.polygonCreated.emit(geom)
107:                 self.tempRubberBand.reset()
108:                 # Update rubberband to show final closed shape
109:                 self.rubberBand.setToGeometry(geom, None)
110:         else:
111:             # Not enough points, reset
112:             self.reset()
113: 
114:     def reset(self):
115:         self.points = []
116:         self.rubberBand.reset()
117:         self.tempRubberBand.reset()

(End of file - total 117 lines)
</content>
```

**Tool: read**

**Input:**
```json
{
  "filePath": "C:\\Users\\vm\\AppData\\Roaming\\QGIS\\QGIS3\\profiles\\default\\python\\plugins\\UAVMissionPlanner\\uav_map_tool.py"
}
```

**Output:**
```
<path>C:\Users\vm\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins\UAVMissionPlanner\uav_map_tool.py</path>
<type>file</type>
<content>1: from qgis.gui import QgsMapTool, QgsRubberBand
2: from qgis.core import QgsWkbTypes, QgsPointXY
3: from qgis.PyQt.QtCore import pyqtSignal, Qt
4: from qgis.PyQt.QtGui import QColor
5: 
6: class UAVAddWaypointTool(QgsMapTool):
7:     waypointCreated = pyqtSignal(float, float) # map_x, map_y
8: 
9:     def __init__(self, canvas):
10:         super().__init__(canvas) # Proper super init
11:         self.canvas = canvas
12:         self.rubberBand = QgsRubberBand(self.canvas, QgsWkbTypes.LineGeometry)
13:         self.rubberBand.setColor(QColor(255, 0, 0))
14:         self.rubberBand.setWidth(2)
15:         self.points = []
16: 
17:     def canvasReleaseEvent(self, event):
18:         # QgsMapTool.canvasReleaseEvent receives a QgsMapMouseEvent
19:         # We can use event.mapPoint() to get QgsPointXY in map coordinates directly
20:         point = event.mapPoint()
21:         
22:         # Emit map coordinates; conversion to Lat/Lon happens in the Dialog to keep Tool generic
23:         self.waypointCreated.emit(point.x(), point.y())
24:         
25:         self.points.append(point)
26:         self.rubberBand.addPoint(point, True)
27:         self.rubberBand.show()
28: 
29:     def reset(self):
30:         self.points = []
31:         self.rubberBand.reset()

(End of file - total 31 lines)
</content>
```

---

## Assistant (Build · glm-5-free · 9.7s)

_Thinking:_

Now let me read the remaining files to get a complete picture.

**Tool: read**

**Input:**
```json
{
  "filePath": "C:\\Users\\vm\\AppData\\Roaming\\QGIS\\QGIS3\\profiles\\default\\python\\plugins\\UAVMissionPlanner\\__init__.py"
}
```

**Output:**
```
<path>C:\Users\vm\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins\UAVMissionPlanner\__init__.py</path>
<type>file</type>
<content>1: # -*- coding: utf-8 -*-
2: def classFactory(iface):
3:     from .uav_mission_planner_plugin import UAVMissionPlannerPlugin
4:     return UAVMissionPlannerPlugin(iface)

(End of file - total 4 lines)
</content>
```

**Tool: read**

**Input:**
```json
{
  "filePath": "C:\\Users\\vm\\AppData\\Roaming\\QGIS\\QGIS3\\profiles\\default\\python\\plugins\\UAVMissionPlanner\\ui_preview.py"
}
```

**Output:**
```
<path>C:\Users\vm\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins\UAVMissionPlanner\ui_preview.py</path>
<type>file</type>
<content>1: import sys
2: from pathlib import Path
3: 
4: from qgis.PyQt.QtWidgets import (
5:     QApplication, QDockWidget, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
6:     QTableWidget, QTableWidgetItem, QMessageBox, QFileDialog, QTabWidget,
7:     QGroupBox, QFormLayout, QDoubleSpinBox, QSpinBox, QComboBox, QLabel,
8:     QSizePolicy, QScrollArea, QHeaderView, QToolButton, QMenu, QAction, QCheckBox
9: )
10: from qgis.PyQt.QtCore import Qt
11: from qgis.PyQt.QtGui import QColor
12: 
13: # UI Preview Class
14: class UAVMissionPlannerDockWidgetPreview(QDockWidget):
15:     def __init__(self):
16:         super().__init__()
17:         self.setWindowTitle("UAV Mission Planner (UI Preview)")
18:         self.resize(350, 600)
19: 
20:         # Main Container
21:         self.main_widget = QWidget()
22:         self.setWidget(self.main_widget)
23:         self.main_layout = QVBoxLayout(self.main_widget)
24:         self.main_layout.setContentsMargins(0, 0, 0, 0)
25: 
26:         # Tabs
27:         self.tabs = QTabWidget()
28:         self.main_layout.addWidget(self.tabs)
29: 
30:         # --- TAB 1: Planning ---
31:         self.tab_planning = QWidget()
32:         self.tabs.addTab(self.tab_planning, "Planning")
33:         self.init_planning_tab()
34: 
35:         # --- TAB 2: Export ---
36:         self.tab_export = QWidget()
37:         self.tabs.addTab(self.tab_export, "Export")
38:         self.init_export_tab()
39: 
40:     def init_planning_tab(self):
41:         outer_layout = QVBoxLayout(self.tab_planning)
42:         outer_layout.setContentsMargins(0, 0, 0, 0)
43: 
44:         # 1. Header (Project Menu)
45:         header_widget = QWidget()
46:         header_layout = QHBoxLayout(header_widget)
47:         header_layout.setContentsMargins(5, 5, 5, 5)
48: 
49:         lbl_title = QLabel("<b>Mission Settings</b>")
50:         header_layout.addWidget(lbl_title)
51: 
52:         header_layout.addStretch()
53: 
54:         self.btn_menu = QToolButton()
55:         self.btn_menu.setText("☰")
56:         self.btn_menu.setPopupMode(QToolButton.InstantPopup)
57:         self.menu_project = QMenu(self.btn_menu)
58:         self.menu_project.addAction("Load Project")
59:         self.menu_project.addAction("Save Project")
60:         self.btn_menu.setMenu(self.menu_project)
61:         header_layout.addWidget(self.btn_menu)
62: 
63:         outer_layout.addWidget(header_widget)
64: 
65:         # 2. Mission Type Controls (Moved Above Tabs)
66:         mission_type_grp = QGroupBox("Mission Type")
67:         mission_type_layout = QFormLayout()
68: 
69:         self.combo_mission_type = QComboBox()
70:         self.combo_mission_type.addItem("Standard Grid (Polygon)", "standard")
71:         self.combo_mission_type.addItem("Simple Grid (Bounding Box)", "bbox")
72:         self.combo_mission_type.addItem("Double Grid (Cross Hatch)", "double")
73:         mission_type_layout.addRow("Type:", self.combo_mission_type)
74: 
75:         mission_type_grp.setLayout(mission_type_layout)
76:         outer_layout.addWidget(mission_type_grp)
77: 
78:         # 3. Scroll Area for Parameters
79:         scroll = QScrollArea()
80:         scroll.setWidgetResizable(True)
81:         scroll.setFrameShape(0)
82:         content = QWidget()
83:         scroll.setWidget(content)
84:         outer_layout.addWidget(scroll)
85: 
86:         layout = QVBoxLayout(content)
87: 
88:         # 4. Sub-Tabs for Camera / Flight
89:         self.tabs_settings = QTabWidget()
90:         layout.addWidget(self.tabs_settings)
91: 
92:         # --- Tab: Camera ---
93:         tab_camera = QWidget()
94:         self.tabs_settings.addTab(tab_camera, "Camera")
95:         layout_cam = QVBoxLayout(tab_camera)
96: 
97:         self.grp_cam = QGroupBox("Camera / Sensor")
98:         form_cam = QFormLayout()
99:         self.combo_camera = QComboBox()
100:         self.combo_camera.addItem("Custom")
101:         form_cam.addRow("Select Camera:", self.combo_camera)
102:         form_cam.addRow("Sensor W (mm):", QDoubleSpinBox())
103:         form_cam.addRow("Sensor H (mm):", QDoubleSpinBox())
104:         form_cam.addRow("Focal Len (mm):", QDoubleSpinBox())
105:         form_cam.addRow("Image W (px):", QSpinBox())
106:         form_cam.addRow("Image H (px):", QSpinBox())
107:         self.grp_cam.setLayout(form_cam)
108:         layout_cam.addWidget(self.grp_cam)
109:         layout_cam.addStretch()
110: 
111:         # --- Tab: Flight ---
112:         tab_flight = QWidget()
113:         self.tabs_settings.addTab(tab_flight, "Flight")
114:         layout_flight = QVBoxLayout(tab_flight)
115: 
116:         self.grp_flight = QGroupBox("Flight Parameters")
117:         form_flight = QFormLayout()
118:         form_flight.addRow("Altitude (m):", QDoubleSpinBox())
119:         form_flight.addRow("Side Overlap (%):", QSpinBox())
120:         form_flight.addRow("Front Overlap (%):", QSpinBox())
121:         form_flight.addRow("Grid Angle:", QSpinBox())
122:         form_flight.addRow("DEM Layer:", QComboBox())
123:         self.grp_flight.setLayout(form_flight)
124:         layout_flight.addWidget(self.grp_flight)
125:         layout_flight.addStretch()
126: 
127:         # 5. Bottom Area (Info & Actions)
128:         bottom_widget = QWidget()
129:         bottom_layout = QVBoxLayout(bottom_widget)
130:         bottom_layout.setContentsMargins(5, 5, 5, 5)
131: 
132:         self.lbl_info = QLabel("GSD: 2.54 cm/px\nTrigger: 15.2m")
133:         bottom_layout.addWidget(self.lbl_info)
134: 
135:         draw_row = QHBoxLayout()
136:         draw_row.addWidget(QPushButton("Draw Area"))
137:         draw_row.addWidget(QPushButton("From Selection"))
138:         draw_row.addWidget(QPushButton("Clear"))
139:         bottom_layout.addLayout(draw_row)
140: 
141:         bottom_layout.addWidget(QPushButton("Generate Mission"))
142: 
143:         outer_layout.addWidget(bottom_widget)
144: 
145:     def init_export_tab(self):
146:         layout = QVBoxLayout(self.tab_export)
147: 
148:         # 1. Header with Hamburger Menu
149:         header_widget = QWidget()
150:         header_layout = QHBoxLayout(header_widget)
151:         header_layout.setContentsMargins(5, 5, 5, 5)
152: 
153:         lbl_title = QLabel("<b>Mission Review</b>")
154:         header_layout.addWidget(lbl_title)
155: 
156:         header_layout.addStretch()
157: 
158:         self.btn_export_menu = QToolButton()
159:         self.btn_export_menu.setText("☰")
160:         self.btn_export_menu.setPopupMode(QToolButton.InstantPopup)
161: 
162:         self.menu_export = QMenu(self.btn_export_menu)
163:         self.menu_export.addAction("Export ArduPilot (.plan)")
164:         self.menu_export.addAction("Export Litchi (.csv)")
165: 
166:         self.btn_export_menu.setMenu(self.menu_export)
167:         header_layout.addWidget(self.btn_export_menu)
168: 
169:         layout.addWidget(header_widget)
170: 
171:         # 2. Table
172:         self.table = QTableWidget()
173:         self.table.setColumnCount(3)
174:         self.table.setHorizontalHeaderLabels(["Lat", "Lon", "Alt"])
175:         header = self.table.horizontalHeader()
176:         header.setSectionResizeMode(QHeaderView.Stretch)
177:         layout.addWidget(self.table)
178: 
179:         # 3. Stats
180:         self.lbl_stats = QLabel("No mission generated.")
181:         layout.addWidget(self.lbl_stats)
182: 
183: # Function to show the preview
184: def show_preview():
185:     dock = UAVMissionPlannerDockWidgetPreview()
186:     dock.show()
187:     return dock
188: 
189: if __name__ == "__main__":
190:     show_preview()

(End of file - total 190 lines)
</content>
```

**Tool: read**

**Input:**
```json
{
  "filePath": "C:\\Users\\vm\\AppData\\Roaming\\QGIS\\QGIS3\\profiles\\default\\python\\plugins\\UAVMissionPlanner\\uav_mission_planner_dialog.py"
}
```

**Output:**
```
<path>C:\Users\vm\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins\UAVMissionPlanner\uav_mission_planner_dialog.py</path>
<type>file</type>
<content>1: import os
2: from qgis.PyQt import uic
3: from qgis.PyQt.QtWidgets import (
4:     QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget, 
5:     QTableWidgetItem, QMessageBox, QFileDialog, QTabWidget, QWidget,
6:     QGroupBox, QFormLayout, QDoubleSpinBox, QSpinBox, QComboBox, QLabel
7: )
8: from qgis.PyQt.QtCore import Qt
9: from qgis.core import QgsProject, QgsCoordinateReferenceSystem, QgsCoordinateTransform, QgsPointXY, QgsRasterLayer
10: from .mission_logic import Mission, MissionWaypoint, ArduPilotExporter, LitchiExporter, AltitudeMode, CameraSpecs
11: from .uav_map_tool import UAVAddWaypointTool
12: from .uav_polygon_tool import UAVPolygonTool
13: from .survey_math import SurveyMath
14: 
15: class UAVMissionPlannerDialog(QDialog):
16:     def __init__(self, iface, parent=None):
17:         super(UAVMissionPlannerDialog, self).__init__(parent)
18:         self.iface = iface
19:         self.mission = Mission()
20:         self.survey_geom = None # Store the polygon
21:         
22:         self.setWindowTitle("UAV Mission Planner")
23:         self.resize(600, 500)
24:         
25:         # Main Layout
26:         layout = QVBoxLayout(self)
27:         self.tabs = QTabWidget()
28:         layout.addWidget(self.tabs)
29:         
30:         # --- TAB 1: Waypoints ---
31:         self.tab_waypoints = QWidget()
32:         self.init_waypoints_tab()
33:         self.tabs.addTab(self.tab_waypoints, "Waypoints")
34:         
35:         # --- TAB 2: Photogrammetry / Survey ---
36:         self.tab_survey = QWidget()
37:         self.init_survey_tab()
38:         self.tabs.addTab(self.tab_survey, "Photogrammetry")
39:         
40:         # Export Buttons (Common)
41:         export_layout = QHBoxLayout()
42:         self.btn_export_ardu = QPushButton("Export ArduPilot")
43:         self.btn_export_ardu.clicked.connect(self.export_ardupilot)
44:         export_layout.addWidget(self.btn_export_ardu)
45:         
46:         self.btn_export_litchi = QPushButton("Export Litchi")
47:         self.btn_export_litchi.clicked.connect(self.export_litchi)
48:         export_layout.addWidget(self.btn_export_litchi)
49:         layout.addLayout(export_layout)
50:         
51:         # Map Tools
52:         self.tool_wp = UAVAddWaypointTool(self.iface.mapCanvas())
53:         self.tool_wp.waypointCreated.connect(self.add_waypoint_from_map)
54:         
55:         self.tool_poly = UAVPolygonTool(self.iface.mapCanvas())
56:         self.tool_poly.polygonCreated.connect(self.on_polygon_created)
57: 
58:     def init_waypoints_tab(self):
59:         layout = QVBoxLayout(self.tab_waypoints)
60:         
61:         # Table
62:         self.table = QTableWidget()
63:         self.table.setColumnCount(4)
64:         self.table.setHorizontalHeaderLabels(["Lat", "Lon", "Alt", "Mode"])
65:         layout.addWidget(self.table)
66:         
67:         # Buttons
68:         btn_layout = QHBoxLayout()
69:         self.btn_draw = QPushButton("Draw Waypoints")
70:         self.btn_draw.clicked.connect(self.start_drawing_wp)
71:         btn_layout.addWidget(self.btn_draw)
72:         
73:         self.btn_clear = QPushButton("Clear Mission")
74:         self.btn_clear.clicked.connect(self.clear_mission)
75:         btn_layout.addWidget(self.btn_clear)
76:         layout.addLayout(btn_layout)
77: 
78:     def init_survey_tab(self):
79:         layout = QVBoxLayout(self.tab_survey)
80:         
81:         # Camera Settings
82:         grp_cam = QGroupBox("Camera Settings")
83:         form_cam = QFormLayout()
84:         
85:         self.spin_sensor_w = QDoubleSpinBox()
86:         self.spin_sensor_w.setValue(13.2)
87:         form_cam.addRow("Sensor Width (mm):", self.spin_sensor_w)
88:         
89:         self.spin_sensor_h = QDoubleSpinBox()
90:         self.spin_sensor_h.setValue(8.8)
91:         form_cam.addRow("Sensor Height (mm):", self.spin_sensor_h)
92:         
93:         self.spin_focal = QDoubleSpinBox()
94:         self.spin_focal.setValue(8.8)
95:         form_cam.addRow("Focal Length (mm):", self.spin_focal)
96:         
97:         self.spin_img_w = QSpinBox()
98:         self.spin_img_w.setRange(0, 10000)
99:         self.spin_img_w.setValue(5472)
100:         form_cam.addRow("Image Width (px):", self.spin_img_w)
101:         
102:         grp_cam.setLayout(form_cam)
103:         layout.addWidget(grp_cam)
104:         
105:         # Flight Settings
106:         grp_flight = QGroupBox("Flight Parameters")
107:         form_flight = QFormLayout()
108:         
109:         self.spin_alt = QDoubleSpinBox()
110:         self.spin_alt.setRange(10, 500)
111:         self.spin_alt.setValue(50)
112:         form_flight.addRow("Altitude (AGL m):", self.spin_alt)
113:         
114:         self.spin_overlap_side = QSpinBox()
115:         self.spin_overlap_side.setRange(0, 99)
116:         self.spin_overlap_side.setValue(70)
117:         form_flight.addRow("Side Overlap (%):", self.spin_overlap_side)
118:         
119:         self.spin_angle = QSpinBox()
120:         self.spin_angle.setRange(0, 360)
121:         self.spin_angle.setValue(0)
122:         form_flight.addRow("Grid Angle (deg):", self.spin_angle)
123:         
124:         # DEM Selection
125:         self.combo_dem = QComboBox()
126:         self.combo_dem.addItem("None (Flat)", None)
127:         self.populate_dem_layers()
128:         form_flight.addRow("Terrain/DEM Layer:", self.combo_dem)
129:         
130:         grp_flight.setLayout(form_flight)
131:         layout.addWidget(grp_flight)
132:         
133:         # Info Label (GSD)
134:         self.lbl_info = QLabel("GSD: N/A")
135:         layout.addWidget(self.lbl_info)
136:         
137:         # Action Buttons
138:         btn_layout = QHBoxLayout()
139:         self.btn_draw_area = QPushButton("Draw Area")
140:         self.btn_draw_area.clicked.connect(self.start_drawing_area)
141:         btn_layout.addWidget(self.btn_draw_area)
142:         
143:         self.btn_gen_grid = QPushButton("Generate Grid")
144:         self.btn_gen_grid.clicked.connect(self.generate_grid)
145:         btn_layout.addWidget(self.btn_gen_grid)
146:         
147:         layout.addLayout(btn_layout)
148:         
149:         # Connect signals for live updates (optional)
150:         self.spin_alt.valueChanged.connect(self.update_info)
151:         self.spin_focal.valueChanged.connect(self.update_info)
152:         self.update_info()
153: 
154:     def populate_dem_layers(self):
155:         # Scan current project for Raster Layers
156:         project = QgsProject.instance()
157:         if not project: return
158:         layers = project.mapLayers().values()
159:         for layer in layers:
160:             if isinstance(layer, QgsRasterLayer):
161:                 self.combo_dem.addItem(layer.name(), layer)
162: 
163:     def update_info(self):
164:         cam = self.get_camera()
165:         alt = self.spin_alt.value()
166:         gsd = cam.calculate_gsd(alt)
167:         fp = cam.calculate_footprint(alt)
168:         self.lbl_info.setText(f"GSD: {gsd:.2f} cm/px | Footprint: {fp[0]:.1f}x{fp[1]:.1f}m")
169: 
170:     def get_camera(self):
171:         return CameraSpecs(
172:             sensor_width_mm=self.spin_sensor_w.value(),
173:             sensor_height_mm=self.spin_sensor_h.value(),
174:             focal_length_mm=self.spin_focal.value(),
175:             image_width_px=self.spin_img_w.value()
176:         )
177: 
178:     # --- Tool Handling ---
179:     def start_drawing_wp(self):
180:         self.iface.mapCanvas().setMapTool(self.tool_wp)
181:         
182:     def start_drawing_area(self):
183:         self.tool_poly.reset()
184:         self.iface.mapCanvas().setMapTool(self.tool_poly)
185:         
186:     def add_waypoint_from_map(self, x, y):
187:         source_crs = self.iface.mapCanvas().mapSettings().destinationCrs()
188:         dest_crs = QgsCoordinateReferenceSystem("EPSG:4326")
189:         transform = QgsCoordinateTransform(source_crs, dest_crs, QgsProject.instance())
190:         pt = transform.transform(QgsPointXY(x, y))
191:         
192:         wp = MissionWaypoint(pt.y(), pt.x(), 50, AltitudeMode.RELATIVE)
193:         self.mission.add_waypoint(wp)
194:         self.refresh_table()
195:         
196:     def on_polygon_created(self, geom):
197:         self.survey_geom = geom
198:         self.iface.mapCanvas().unsetMapTool(self.tool_poly)
199:         QMessageBox.information(self, "Area Set", "Survey area defined successfully.")
200:         
201:     def generate_grid(self):
202:         if not self.survey_geom:
203:             QMessageBox.warning(self, "Error", "Please draw a survey area first.")
204:             return
205:             
206:         cam = self.get_camera()
207:         alt = self.spin_alt.value()
208:         angle = self.spin_angle.value()
209:         overlap = self.spin_overlap_side.value()
210:         
211:         dem_layer = self.combo_dem.currentData()
212:         dem_provider = dem_layer.dataProvider() if dem_layer else None
213:         
214:         waypoints = SurveyMath.generate_grid(
215:             self.survey_geom, angle, alt, overlap, 0, cam, 
216:             dem_provider, QgsProject
217:         )
218:         
219:         if not waypoints:
220:             QMessageBox.warning(self, "Error", "No waypoints generated. Check parameters or area size.")
221:             return
222:             
223:         # Append or Replace? Let's replace for now or append? User might want to chain.
224:         # But usually grid is the mission.
225:         # self.mission.clear() # Optional: clear previous
226:         for wp in waypoints:
227:             self.mission.add_waypoint(wp)
228:             
229:         self.refresh_table()
230:         self.tabs.setCurrentIndex(0) # Switch to WP tab
231:         
232:     def refresh_table(self):
233:         self.table.setRowCount(0)
234:         for wp in self.mission.waypoints:
235:             row = self.table.rowCount()
236:             self.table.insertRow(row)
237:             self.table.setItem(row, 0, QTableWidgetItem(f"{wp.lat:.6f}"))
238:             self.table.setItem(row, 1, QTableWidgetItem(f"{wp.lon:.6f}"))
239:             self.table.setItem(row, 2, QTableWidgetItem(f"{wp.alt:.1f}"))
240:             self.table.setItem(row, 3, QTableWidgetItem(wp.alt_mode.name))
241:             
242:     def clear_mission(self):
243:         self.mission.clear()
244:         self.tool_wp.reset()
245:         self.tool_poly.reset()
246:         self.refresh_table()
247:         self.survey_geom = None
248:         
249:     def export_ardupilot(self):
250:         filename, _ = QFileDialog.getSaveFileName(self, "Export ArduPilot Mission", "", "Plan Files (*.plan)")
251:         if filename:
252:             ArduPilotExporter.export(self.mission, filename)
253:             QMessageBox.information(self, "Success", "Mission exported to ArduPilot format.")
254: 
255:     def export_litchi(self):
256:         filename, _ = QFileDialog.getSaveFileName(self, "Export Litchi Mission", "", "CSV Files (*.csv)")
257:         if filename:
258:             LitchiExporter.export(self.mission, filename)
259:             QMessageBox.information(self, "Success", "Mission exported to Litchi format.")

(End of file - total 259 lines)
</content>
```

---

## Assistant (Build · glm-5-free · 34.1s)

_Thinking:_

Now I have a complete picture of the project. Let me analyze it and provide improvement suggestions.

The project is a QGIS plugin for UAV (drone) mission planning. It allows users to:
1. Define camera/sensor parameters
2. Set flight parameters (altitude, overlap, angle)
3. Draw survey areas (polygons)
4. Generate flight grids for photogrammetry missions
5. Export to ArduPilot (.plan) and Litchi (.csv) formats

Key areas for improvement:

**Code Quality:**
1. Duplicate code - `uav_mission_planner_dialog.py` and `uav_mission_planner_dock.py` have similar functionality
2. No type hints
3. No documentation/docstrings
4. No tests
5. No README or documentation
6. Error handling could be improved
7. No logging (using print statements)

**Architecture:**
1. `survey_math.py` has a very long method (`_calculate_transects` is ~160 lines) that could be refactored
2. The `_calculate_transects` method has significant code duplication between multipart and single polygon cases
3. No separation between business logic and UI in some places

**Features:**
1. No validation for altitude ranges based on regulations
2. No battery/flight time estimation
3. No home position setting
4. No takeoff/landing waypoints
5. DEM support is incomplete (parameter passed but not used)
6. No ability to edit waypoints manually
7. No mission preview in 3D
8. No support for additional waypoint actions

**UI/UX:**
1. No progress indicator during grid generation
2. No undo/redo functionality
3. No mission statistics (total distance, estimated time, number of photos)

**Testing:**
1. No unit tests
2. No integration tests

**Build/Deployment:**
1. No metadata.txt (required for QGIS plugins)
2. No setup.py or pyproject.toml
3. No icon.svg file present

Let me provide a concise summary for the user.

## UAV Mission Planner - Code Review Summary

### Architecture Issues
| File | Issue |
|------|-------|
| `survey_math.py:21-232` | `_calculate_transects()` is 210 lines with duplicated logic for multipart/single polygon |
| `uav_mission_planner_dialog.py` | Appears unused - duplicates `uav_mission_planner_dock.py` |
| `mission_logic.py` | DEM provider passed but never used in altitude calculations |

### Missing Essentials
- `metadata.txt` - Required for QGIS plugin installation
- `icon.svg` - Referenced but doesn't exist
- No tests, README, or documentation
- No type hints or docstrings

### Feature Gaps
- No flight time/distance estimation
- No battery consumption calculation  
- No takeoff/landing waypoint automation
- No waypoint editing capability
- No 3D preview

### Quick Wins
1. Delete `uav_mission_planner_dialog.py` (unused)
2. Refactor `_calculate_transects()` into smaller methods
3. Add `metadata.txt` with plugin metadata
4. Add type hints and docstrings
5. Implement flight statistics (distance, time, photos)

Would you like me to implement any of these improvements?

---

