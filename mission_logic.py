import json
import csv
import math
import os
import xml.etree.ElementTree as ET
from enum import Enum
from typing import Optional, List, Tuple, Any, Dict

class AltitudeMode(Enum):
    RELATIVE = 0 
    ABSOLUTE = 1 
    TERRAIN = 2  

class DroneSpecs:
    def __init__(self, name: str = "Custom", sensor_width_mm: float = 13.2, sensor_height_mm: float = 8.8, 
                 focal_length_mm: float = 8.8, image_width_px: int = 5472, image_height_px: int = 3648,
                 battery_capacity_mah: int = 5000, flight_time_min: int = 30):
        self.name = name
        self.sensor_width = sensor_width_mm
        self.sensor_height = sensor_height_mm
        self.focal_length = focal_length_mm
        self.image_width = image_width_px
        self.image_height = image_height_px
        self.battery_capacity_mah = battery_capacity_mah
        self.flight_time_min = flight_time_min

    def calculate_footprint(self, altitude_m: float) -> Tuple[float, float]:
        if self.focal_length <= 0: return (0.0, 0.0)
        w = (self.sensor_width * altitude_m) / self.focal_length
        h = (self.sensor_height * altitude_m) / self.focal_length
        return (w, h)

    def calculate_gsd(self, altitude_m: float) -> float:
        if self.focal_length <= 0 or self.image_width <= 0: return 0.0
        gsd_m = (self.sensor_width / self.image_width) * (altitude_m / self.focal_length)
        return gsd_m * 100
    
    @staticmethod
    def load_drones(xml_path: str) -> List['DroneSpecs']:
        drones: List[DroneSpecs] = []
        try:
            tree = ET.parse(xml_path)
            root = tree.getroot()
            for drone_elem in root.findall('Drone'):
                drone = DroneSpecs(
                    name=drone_elem.findtext('name', 'Custom'),
                    sensor_width_mm=float(drone_elem.findtext('senw') or 13.2),
                    sensor_height_mm=float(drone_elem.findtext('senh') or 8.8),
                    focal_length_mm=float(drone_elem.findtext('flen') or 8.8),
                    image_width_px=int(drone_elem.findtext('imgw') or 5472),
                    image_height_px=int(drone_elem.findtext('imgh') or 3648),
                    battery_capacity_mah=int(drone_elem.findtext('battery_capacity_mah') or 5000),
                    flight_time_min=int(drone_elem.findtext('flight_time_min') or 30)
                )
                drones.append(drone)
        except Exception as e:
            print(f"Error loading drones: {e}")
        return drones

CameraSpecs = DroneSpecs

class WaypointCommand:
    COMMAND_TYPES = {
        'photo': {'name': 'Take Photo', 'mav_cmd': 203, 'params': []},
        'start_video': {'name': 'Start Video', 'mav_cmd': 2500, 'params': []},
        'stop_video': {'name': 'Stop Video', 'mav_cmd': 2501, 'params': []},
        'delay': {'name': 'Delay', 'mav_cmd': 93, 'params': [('time', 'Time (s)', 0)]},
        'speed': {'name': 'Set Speed', 'mav_cmd': 178, 'params': [('speed', 'Speed (m/s)', 5)]},
        'gimbal_pitch': {'name': 'Gimbal Pitch', 'mav_cmd': 205, 'params': [('pitch', 'Pitch (°)', -90)]},
        'gimbal_yaw': {'name': 'Gimbal Yaw', 'mav_cmd': 1000, 'params': [('yaw', 'Yaw (°)', 0), ('flags', 'Frame (0=body, 16=earth)', 0)]},
        'gimbal_manager_pitchyaw': {'name': 'Gimbal Manager Pitch/Yaw', 'mav_cmd': 1000, 'params': [('pitch', 'Pitch (deg)', 0), ('yaw', 'Yaw (deg)', 0), ('pitch_rate', 'Pitch Rate (deg/s)', 0), ('yaw_rate', 'Yaw Rate (deg/s)', 0), ('gimbal_flags', 'Gimbal Flags', 0)]},
        'roi': {'name': 'Set ROI', 'mav_cmd': 201, 'params': [('lat', 'Lat', 0), ('lon', 'Lon', 0), ('alt', 'Alt', 0)]},
        'servo': {'name': 'Set Servo', 'mav_cmd': 183, 'params': [('channel', 'Channel', 1), ('pwm', 'PWM', 1500)]},
        'relay': {'name': 'Set Relay', 'mav_cmd': 181, 'params': [('relay', 'Relay #', 1), ('state', 'State (0/1)', 1)]},
    }
    
    def __init__(self, command_type: str, parameters: dict = {}):
        self.command_type = command_type
        self.parameters = parameters or {}
    
    def get_mav_cmd(self) -> int:
        return self.COMMAND_TYPES.get(self.command_type, {}).get('mav_cmd', 0)
    
    def get_params_list(self) -> list:
        params = [0, 0, 0, 0, 0, 0, 0]
        cmd_info = self.COMMAND_TYPES.get(self.command_type, {})
        param_defs = cmd_info.get('params', [])
        for i, (key, _, _) in enumerate(param_defs):
            if i < 7 and key in self.parameters:
                params[i] = self.parameters[key]
        return params
    
    @staticmethod
    def get_litchi_action_type(command_type: str) -> int:
        LITCHI_ACTIONS = {
            'photo': 1,
            'start_video': 2,
            'stop_video': 3,
            'delay': 0,
            'speed': -1,
            'gimbal_pitch': 5,
            'gimbal_yaw': 4,
        }
        return LITCHI_ACTIONS.get(command_type, -1)

class MissionWaypoint:
    def __init__(self, lat, lon, alt, alt_mode=AltitudeMode.RELATIVE):
        self.lat = lat
        self.lon = lon
        self.alt = alt
        self.alt_mode = alt_mode
        self.speed = None
        self.heading = 0.0
        self.gimbal_pitch = -90.0
        self.commands: List[WaypointCommand] = []
        self.curve_size = 0.0
        self.loiter_time = 0.0

    def to_dict(self):
        return {
            'lat': self.lat,
            'lon': self.lon,
            'alt': self.alt,
            'alt_mode': self.alt_mode.value,
            'speed': self.speed,
            'heading': self.heading,
            'gimbal_pitch': self.gimbal_pitch,
            'commands': [{'type': c.command_type, 'params': c.parameters} for c in self.commands],
            'loiter_time': self.loiter_time
        }

class Mission:
    def __init__(self):
        self.waypoints: List[MissionWaypoint] = []
        self.home_location: Optional[Tuple[float, float, float]] = None
        self.roi_location: Optional[Tuple[float, float, float]] = None
        self.gimbal_pitch: int = -90
        self.photo_interval_dist: float = 0.0 
        self.flight_speed: float = 5.0
        self.flight_time_per_battery: int = 30
        self.battery_capacity_mah: int = 5000
        self.stay_time: float = 0.0
        self.start_recording: bool = False
        self.stop_recording: bool = False
        self.fixed_heading: Optional[int] = None

    def add_waypoint(self, wp):
        self.waypoints.append(wp)

    def clear(self):
        self.waypoints = []
        self.photo_interval_dist = 0.0

    def _haversine_distance(self, lat1, lon1, lat2, lon2):
        lat1_rad, lon1_rad = math.radians(lat1), math.radians(lon1)
        lat2_rad, lon2_rad = math.radians(lat2), math.radians(lon2)
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        return 6371000 * c

    def calculate_stats(self):
        total_distance = 0.0
        for i in range(1, len(self.waypoints)):
            wp1, wp2 = self.waypoints[i-1], self.waypoints[i]
            total_distance += self._haversine_distance(wp1.lat, wp1.lon, wp2.lat, wp2.lon)
        
        flight_time_s = total_distance / self.flight_speed if self.flight_speed > 0 else 0
        photo_count = 0
        if self.photo_interval_dist > 0:
            photo_count = int(total_distance / self.photo_interval_dist) + 1
        
        return {
            'distance_m': total_distance,
            'flight_time_s': flight_time_s,
            'photo_count': photo_count
        }

    def calculate_battery_requirements(self):
        if not self.waypoints:
            return {
                'total_flight_time_min': 0,
                'batteries_needed': 1,
                'swap_points': [],
                'rth_waypoints': []
            }
        
        home_lat, home_lon = None, None
        if self.home_location:
            home_lat, home_lon = self.home_location[0], self.home_location[1]
        else:
            home_lat = self.waypoints[0].lat
            home_lon = self.waypoints[0].lon
        
        max_time_per_battery = self.flight_time_per_battery * 60
        cumulative_time = 0.0
        swap_points = []
        rth_waypoints = []
        current_segment_start = 0
        current_segment_time = 0.0
        
        for i in range(1, len(self.waypoints)):
            wp1, wp2 = self.waypoints[i-1], self.waypoints[i]
            dist = self._haversine_distance(wp1.lat, wp1.lon, wp2.lat, wp2.lon)
            segment_time = dist / self.flight_speed if self.flight_speed > 0 else 0
            
            rth_dist = self._haversine_distance(wp2.lat, wp2.lon, home_lat, home_lon)
            rth_time = rth_dist / self.flight_speed if self.flight_speed > 0 else 0
            
            if current_segment_time + segment_time + rth_time > max_time_per_battery:
                swap_points.append(i - 1)
                rth_waypoints.append(i - 1)
                current_segment_time = rth_time + segment_time
            else:
                current_segment_time += segment_time
            
            cumulative_time += segment_time
        
        total_flight_time_min = cumulative_time / 60.0
        batteries_needed = len(swap_points) + 1
        
        return {
            'total_flight_time_min': total_flight_time_min,
            'batteries_needed': batteries_needed,
            'swap_points': swap_points,
            'rth_waypoints': rth_waypoints,
            'flight_time_per_battery_min': self.flight_time_per_battery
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
        
        # Set ROI if defined
        if mission.roi_location:
            item = {
                "autoContinue": True,
                "command": 201, # MAV_CMD_DO_SET_ROI
                "doJumpId": seq + 1,
                "frame": 0, # MAV_FRAME_GLOBAL
                "params": [
                    0, 0, 0, 0,
                    mission.roi_location[0],
                    mission.roi_location[1],
                    mission.roi_location[2]
                ],
                "type": "SimpleItem"
            }
            mission_items.append(item)
            seq += 1
            
        # Set Gimbal Pitch
        item = {
            "autoContinue": True,
            "command": 1000, # MAV_CMD_DO_GIMBAL_MANAGER_PITCHYAW
            "doJumpId": seq + 1,
            "frame": 2, 
            "params": [
                mission.gimbal_pitch,
                0, # Yaw
                0, 0, 0, 0, 0
            ],
            "type": "SimpleItem"
        }
        mission_items.append(item)
        seq += 1
        
        # Start Recording if enabled
        if mission.start_recording:
            item = {
                "autoContinue": True,
                "command": 2500, # MAV_CMD_VIDEO_START_CAPTURE
                "doJumpId": seq + 1,
                "frame": 2,
                "params": [0, 0, 0, 0, 0, 0, 0],
                "type": "SimpleItem"
            }
            mission_items.append(item)
            seq += 1
        
        # Add Camera Trigger Command if interval is set
        if mission.photo_interval_dist > 0:
            item = {
                "autoContinue": True,
                "command": 206,
                "doJumpId": seq + 1,
                "frame": 2, 
                "params": [
                    mission.photo_interval_dist,
                    0, 
                    1, 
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
            
            loiter = mission.stay_time if mission.stay_time > 0 else 0
            
            item = {
                "autoContinue": True,
                "command": 16, 
                "doJumpId": seq + 1,
                "frame": frame,
                "params": [
                    loiter,
                    0, 0, 0,
                    wp.lat,
                    wp.lon,
                    wp.alt
                ],
                "type": "SimpleItem"
            }
            mission_items.append(item)
            seq += 1
            
            if mission.fixed_heading is not None:
                heading_item = {
                    "autoContinue": True,
                    "command": 115, # MAV_CMD_CONDITION_YAW
                    "doJumpId": seq + 1,
                    "frame": 2,
                    "params": [mission.fixed_heading, 0, 1, 0, 0, 0, 0],
                    "type": "SimpleItem"
                }
                mission_items.append(heading_item)
                seq += 1
            
            for cmd in wp.commands:
                cmd_item = {
                    "autoContinue": True,
                    "command": cmd.get_mav_cmd(),
                    "doJumpId": seq + 1,
                    "frame": 2,
                    "params": cmd.get_params_list(),
                    "type": "SimpleItem"
                }
                mission_items.append(cmd_item)
                seq += 1
        
        # Stop Recording if enabled
        if mission.stop_recording:
            item = {
                "autoContinue": True,
                "command": 2501, # MAV_CMD_VIDEO_STOP_CAPTURE
                "doJumpId": seq + 1,
                "frame": 2,
                "params": [0, 0, 0, 0, 0, 0, 0],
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
        total_wp = len(mission.waypoints)
        
        for idx, wp in enumerate(mission.waypoints):
            heading = mission.fixed_heading if mission.fixed_heading is not None else wp.heading
            gimbal_pitch = mission.gimbal_pitch if mission.gimbal_pitch is not None else wp.gimbal_pitch
            
            poi_lat = mission.roi_location[0] if mission.roi_location else 0
            poi_lon = mission.roi_location[1] if mission.roi_location else 0
            poi_alt = mission.roi_location[2] if mission.roi_location else 0
            
            row = {
                "latitude": wp.lat,
                "longitude": wp.lon,
                "altitude(m)": wp.alt,
                "heading(deg)": heading,
                "curvesize(m)": wp.curve_size,
                "rotationdir": 0, 
                "gimbalmode": 1 if mission.roi_location else 0, 
                "gimbalpitchangle": gimbal_pitch,
                "altitudemode": 1 if wp.alt_mode == AltitudeMode.TERRAIN else 0, 
                "speed(m/s)": wp.speed if wp.speed else mission.flight_speed,
                "poi_latitude": poi_lat,
                "poi_longitude": poi_lon,
                "poi_altitude(m)": poi_alt,
                "poi_altitudemode": 0,
                "photo_timeinterval": -1,
                "photo_distinterval": -1
            }
            
            for i in range(1, 16):
                row[f"actiontype{i}"] = -1
                row[f"actionparam{i}"] = 0
            
            action_idx = 1
            
            if idx == 0 and mission.start_recording:
                row["actiontype1"] = 2
                row["actionparam1"] = 0
                action_idx = 2
            
            if mission.stay_time and mission.stay_time > 0:
                row[f"actiontype{action_idx}"] = 0
                row[f"actionparam{action_idx}"] = mission.stay_time
                action_idx += 1
            
            if mission.fixed_heading is not None:
                row[f"actiontype{action_idx}"] = 4
                row[f"actionparam{action_idx}"] = mission.fixed_heading
                action_idx += 1
            
            if mission.photo_interval_dist > 0:
                row[f"actiontype{action_idx}"] = 1
                row[f"actionparam{action_idx}"] = 0
                action_idx += 1
            
            if idx == total_wp - 1 and mission.stop_recording:
                row[f"actiontype{action_idx}"] = 3
                row[f"actionparam{action_idx}"] = 0
            
            rows.append(row)

        with open(filepath, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()
            for row in rows:
                writer.writerow(row)
