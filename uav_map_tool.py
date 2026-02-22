from qgis.gui import QgsMapTool, QgsRubberBand
from qgis.core import QgsWkbTypes, QgsPointXY
from qgis.PyQt.QtCore import pyqtSignal, Qt
from qgis.PyQt.QtGui import QColor

class UAVAddWaypointTool(QgsMapTool):
    waypointCreated = pyqtSignal(float, float) # map_x, map_y

    def __init__(self, canvas):
        super().__init__(canvas) # Proper super init
        self.canvas = canvas
        self.rubberBand = QgsRubberBand(self.canvas, QgsWkbTypes.LineGeometry)
        self.rubberBand.setColor(QColor(255, 0, 0))
        self.rubberBand.setWidth(2)
        self.points = []

    def canvasReleaseEvent(self, event):
        # QgsMapTool.canvasReleaseEvent receives a QgsMapMouseEvent
        # We can use event.mapPoint() to get QgsPointXY in map coordinates directly
        point = event.mapPoint()
        
        # Emit map coordinates; conversion to Lat/Lon happens in the Dialog to keep Tool generic
        self.waypointCreated.emit(point.x(), point.y())
        
        self.points.append(point)
        self.rubberBand.addPoint(point, True)
        self.rubberBand.show()

    def reset(self):
        self.points = []
        self.rubberBand.reset()
