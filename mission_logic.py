import json
import csv
import math
from enum import Enum

class AltitudeMode(Enum):
    RELATIVE = 0 
    ABSOLUTE = 1 
    TERRAIN = 2  

class CameraSpecs:
    def __init__(self, name="Custom", sensor_width_mm=13.2, sensor_height_mm=8.8, focal_length_mm=8.8, image_width_px=5472, image_height_px=3648):
        self.name = name
        self.sensor_width = sensor_width_mm
        self.sensor_height = sensor_height_mm
        self.focal_length = focal_length_mm
        self.image_width = image_width_px
        self.image_height = image_height_px

    def calculate_footprint(self, altitude_m):
        if self.focal_length <= 0: return (0,0)
        w = (self.sensor_width * altitude_m) / self.focal_length
        h = (self.sensor_height * altitude_m) / self.focal_length
        return (w, h)

    def calculate_gsd(self, altitude_m):
        if self.focal_length <= 0 or self.image_width <= 0: return 0
        gsd_m = (self.sensor_width / self.image_width) * (altitude_m / self.focal_length)
        return gsd_m * 100

class MissionWaypoint:
    def __init__(self, lat, lon, alt, alt_mode=AltitudeMode.RELATIVE):
        self.lat = lat
        self.lon = lon
        self.alt = alt
        self.alt_mode = alt_mode
        self.speed = 5.0 
        self.heading = 0.0 
        self.gimbal_pitch = -90.0 
        self.actions = [] 
        self.curve_size = 0.0 

    def to_dict(self):
        return {
            'lat': self.lat,
            'lon': self.lon,
            'alt': self.alt,
            'alt_mode': self.alt_mode.value,
            'speed': self.speed,
            'heading': self.heading,
            'gimbal_pitch': self.gimbal_pitch
        }

class Mission:
    def __init__(self):
        self.waypoints = []
        self.home_location = None 
        self.photo_interval_dist = 0.0 
        self.flight_speed = 5.0

    def add_waypoint(self, wp):
        self.waypoints.append(wp)

    def clear(self):
        self.waypoints = []
        self.photo_interval_dist = 0.0

    def calculate_stats(self):
        import math
        total_distance = 0.0
        for i in range(1, len(self.waypoints)):
            wp1, wp2 = self.waypoints[i-1], self.waypoints[i]
            lat1, lon1 = math.radians(wp1.lat), math.radians(wp1.lon)
            lat2, lon2 = math.radians(wp2.lat), math.radians(wp2.lon)
            dlat, dlon = lat2 - lat1, lon2 - lon1
            a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
            c = 2 * math.asin(math.sqrt(a))
            total_distance += 6371000 * c
        
        flight_time = total_distance / self.flight_speed if self.flight_speed > 0 else 0
        photo_count = 0
        if self.photo_interval_dist > 0:
            photo_count = int(total_distance / self.photo_interval_dist) + 1
        
        return {
            'distance_m': total_distance,
            'flight_time_s': flight_time,
            'photo_count': photo_count
        }

class ArduPilotExporter:
    @staticmethod
    def export(mission, filepath):
        mission_items = []
        seq = 0
        
        # Home position (Item 0)
        home_lat = mission.home_location[0] if mission.home_location else (mission.waypoints[0].lat if mission.waypoints else 0)
        home_lon = mission.home_location[1] if mission.home_location else (mission.waypoints[0].lon if mission.waypoints else 0)
        home_alt = mission.home_location[2] if mission.home_location else 0
        
        # Note: In .plan format, item 0 is plannedHomePosition usually, 
        # but in the items list, sometimes it starts with takeoff.
        # We will follow the QGC Plan format structure where items list are the mission commands.
        
        # Add Camera Trigger Command if interval is set
        if mission.photo_interval_dist > 0:
            # MAV_CMD_DO_SET_CAM_TRIGG_DIST = 206
            item = {
                "autoContinue": True,
                "command": 206,
                "doJumpId": seq + 1,
                "frame": 2, # MAV_FRAME_MISSION
                "params": [
                    mission.photo_interval_dist, # Param 1: Distance
                    0, # Param 2: Shutter integration (0=ignore)
                    1, # Param 3: Trigger immediately (1=yes)
                    0, 0, 0, 0
                ],
                "type": "SimpleItem"
            }
            mission_items.append(item)
            seq += 1

        # Waypoints
        for wp in mission.waypoints:
            frame = 3 
            if wp.alt_mode == AltitudeMode.ABSOLUTE:
                frame = 0
            elif wp.alt_mode == AltitudeMode.TERRAIN:
                frame = 10
            
            item = {
                "autoContinue": True,
                "command": 16, 
                "doJumpId": seq + 1,
                "frame": frame,
                "params": [
                    0, 0, 0, 0,
                    wp.lat,
                    wp.lon,
                    wp.alt
                ],
                "type": "SimpleItem"
            }
            mission_items.append(item)
            seq += 1

        plan = {
            "fileType": "Plan",
            "geoFence": {"circles": [], "polygons": [], "version": 2},
            "groundStation": "QGIS UAV Plugin",
            "mission": {
                "cruiseSpeed": 15,
                "firmwareType": 12, 
                "hoverSpeed": 5,
                "items": mission_items,
                "plannedHomePosition": [home_lat, home_lon, home_alt],
                "vehicleType": 2, 
                "version": 2
            },
            "rallyPoints": {"points": [], "version": 2},
            "version": 1
        }
        
        with open(filepath, 'w') as f:
            json.dump(plan, f, indent=4)

class LitchiExporter:
    @staticmethod
    def export(mission, filepath):
        headers = [
            "latitude", "longitude", "altitude(m)", "heading(deg)", 
            "curvesize(m)", "rotationdir", "gimbalmode", "gimbalpitchangle", 
            "actiontype1", "actionparam1", "actiontype2", "actionparam2",
            "actiontype3", "actionparam3", "actiontype4", "actionparam4",
            "actiontype5", "actionparam5", "actiontype6", "actionparam6",
            "actiontype7", "actionparam7", "actiontype8", "actionparam8",
            "actiontype9", "actionparam9", "actiontype10", "actionparam10",
            "actiontype11", "actionparam11", "actiontype12", "actionparam12",
            "actiontype13", "actionparam13", "actiontype14", "actionparam14",
            "actiontype15", "actionparam15", "altitudemode", "speed(m/s)", 
            "poi_latitude", "poi_longitude", "poi_altitude(m)", "poi_altitudemode", 
            "photo_timeinterval", "photo_distinterval"
        ]
        
        rows = []
        for wp in mission.waypoints:
            row = {
                "latitude": wp.lat,
                "longitude": wp.lon,
                "altitude(m)": wp.alt,
                "heading(deg)": wp.heading,
                "curvesize(m)": wp.curve_size,
                "rotationdir": 0, 
                "gimbalmode": 0, 
                "gimbalpitchangle": wp.gimbal_pitch,
                "altitudemode": 1 if wp.alt_mode == AltitudeMode.TERRAIN else 0, 
                "speed(m/s)": wp.speed,
                "poi_latitude": 0, "poi_longitude": 0, "poi_altitude(m)": 0, "poi_altitudemode": 0,
                "photo_timeinterval": -1,
                "photo_distinterval": mission.photo_interval_dist if mission.photo_interval_dist > 0 else -1
            }
            
            for i in range(1, 16):
                row[f"actiontype{i}"] = -1
                row[f"actionparam{i}"] = 0
                
            rows.append(row)

        with open(filepath, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()
            for row in rows:
                writer.writerow(row)
