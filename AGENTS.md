# UAV Mission Planner - Agent Guidelines

## Project Overview

This is a QGIS Python plugin for planning UAV/drone survey missions. It generates grid-based flight patterns for photogrammetry and exports to ArduPilot (.plan) and Litchi (.csv) formats.

## Build/Test Commands

This is a QGIS plugin with no external test framework. Testing must be done within QGIS:

```bash
# Reload plugin in QGIS (run in QGIS Python Console)
import importlib
import UAVMissionPlanner
importlib.reload(UAVMissionPlanner)

# Or restart QGIS to fully reload changes
```

For UI preview outside QGIS (limited):
```bash
python ui_preview.py  # Requires QGIS Python environment
```

## Code Style Guidelines

### Imports Order
1. Standard library (sorted alphabetically)
2. QGIS core imports (grouped in single import statement)
3. QGIS PyQt imports (grouped)
4. Relative imports for local modules

```python
import os
import json
import math
from enum import Enum

from qgis.core import (
    QgsGeometry, QgsPointXY, QgsCoordinateReferenceSystem,
    QgsCoordinateTransform, QgsProject
)
from qgis.PyQt.QtWidgets import QDockWidget, QWidget, QVBoxLayout
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QColor

from .mission_logic import Mission, MissionWaypoint
```

### Naming Conventions
- **Classes**: PascalCase with `UAV` prefix for public classes (e.g., `UAVMissionPlannerDockWidget`, `UAVPolygonTool`)
- **Functions/Methods**: snake_case (e.g., `calculate_spacings`, `generate_grid`)
- **Private Methods**: Prefix with underscore (e.g., `_get_utm_crs`, `_calculate_transects`)
- **Constants**: UPPER_SNAKE_CASE at module level (e.g., `MAX_TRANSECTS`, `DEBUG`)
- **Variables**: snake_case (e.g., `spacing_side`, `flight_altitude`)

### Code Patterns

#### Static Methods
Utility classes use `@staticmethod` for stateless operations:
```python
class SurveyMath:
    @staticmethod
    def calculate_spacings(camera, altitude, overlap_side, overlap_front):
        ...
```

#### Error Handling
Return tuples with error messages for recoverable errors:
```python
def _calculate_transects(...):
    try:
        # ... operations ...
        return waypoints, None  # Success: (result, None)
    except Exception as e:
        return [], str(e)  # Error: ([], error_message)
```

Use try/except in UI code with user-friendly messages:
```python
try:
    result = SurveyMath.generate_grid(...)
    if not result:
        QMessageBox.warning(self, "Error", "No waypoints generated.")
except Exception as e:
    import traceback
    traceback.print_exc()
    QMessageBox.critical(self, "Error", f"Failed: {str(e)}")
```

#### Debug Logging
Use module-level `debug_print()` function:
```python
DEBUG = True

def debug_print(msg):
    if DEBUG:
        print(f"[UAV SurveyMath] {msg}")
```

### Geometry/CRS Handling

Always transform to UTM for calculations, output in WGS84:
```python
# Get WGS84 coordinates from any CRS
wgs84 = QgsCoordinateReferenceSystem("EPSG:4326")
utm_crs = self._get_utm_crs(lon, lat)

# Transform to UTM for metric calculations
transform = QgsCoordinateTransform(source_crs, utm_crs, QgsProject.instance())
polygon_utm = QgsGeometry(polygon_geom)
polygon_utm.transform(transform)

# Transform results back to WGS84 for output
to_wgs84 = QgsCoordinateTransform(utm_crs, wgs84, QgsProject.instance())
```

### Safety Limits
Apply limits to prevent QGIS freezing on large areas:
```python
MAX_TRANSECTS = 500
MAX_POINTS_PER_TRANSECT = 1000
n_transects = min(int(diag / spacing_side) + 2, MAX_TRANSECTS)
```

### Qt/UI Patterns

Use parent widget for QMessageBox:
```python
QMessageBox.warning(self, "Title", "Message")  # Good
QMessageBox.warning(None, "Title", "Message")  # Avoid
```

Connect signals with method references:
```python
self.btn_draw_area.clicked.connect(self.start_drawing_area)
self.spin_alt.valueChanged.connect(self.update_info)
```

## File Structure

```
UAVMissionPlanner/
├── __init__.py              # Plugin entry point (classFactory)
├── uav_mission_planner_plugin.py  # Main plugin class
├── uav_mission_planner_dock.py    # Dock widget UI and logic
├── survey_math.py           # Grid generation calculations
├── mission_logic.py         # Mission/waypoint data models, exporters
├── uav_map_tool.py          # Map tool for adding waypoints
├── uav_polygon_tool.py      # Map tool for drawing polygons
└── ui_preview.py            # Standalone UI preview
```

## Key Classes

- `SurveyMath`: Static methods for grid calculations, CRS transforms
- `Mission`: Waypoint container with statistics calculation
- `MissionWaypoint`: Single waypoint with lat/lon/alt/heading
- `CameraSpecs`: Camera sensor parameters for GSD/footprint calculations
- `ArduPilotExporter`: Exports to QGroundControl .plan format
- `LitchiExporter`: Exports to Litchi CSV format
