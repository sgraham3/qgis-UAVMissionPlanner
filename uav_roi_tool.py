from qgis.gui import QgsMapToolEmitPoint
from qgis.PyQt.QtCore import pyqtSignal

class UAVSetROITool(QgsMapToolEmitPoint):
    roiSet = pyqtSignal(float, float)

    def __init__(self, canvas):
        super().__init__(canvas)

    def canvasReleaseEvent(self, event):
        point = self.toMapCoordinates(event.pos())
        self.roiSet.emit(point.x(), point.y())
