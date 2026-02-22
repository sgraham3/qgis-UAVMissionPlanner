# -*- coding: utf-8 -*-
def classFactory(iface):
    from .uav_mission_planner_plugin import UAVMissionPlannerPlugin
    return UAVMissionPlannerPlugin(iface)
