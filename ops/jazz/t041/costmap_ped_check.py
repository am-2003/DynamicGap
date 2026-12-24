#!/usr/bin/env python3
# T041: do pedestrians appear in the global costmap? Counts lethal cells (>=99, or costmap 254 in 0..100 scale = 100)
# within 0.4 m of each ped that are free in /map.
import rospy, math
from nav_msgs.msg import OccupancyGrid
import importlib
rospy.init_node("t041_costmap_check", anonymous=True)
cm = rospy.wait_for_message("/rto/move_base_flex/global_costmap/costmap", OccupancyGrid, timeout=10)
mp = rospy.wait_for_message("/map", OccupancyGrid, timeout=10)
peds = []
for topic, mod, cls in [("/pedsim_simulator/simulated_agents", "pedsim_msgs.msg", "AgentStates")]:
    msg = rospy.wait_for_message(topic, getattr(importlib.import_module(mod), cls), timeout=10)
    peds = [(a.pose.position.x, a.pose.position.y) for a in msg.agent_states]
def cell(g, x, y):
    i = int((x - g.info.origin.position.x) / g.info.resolution); j = int((y - g.info.origin.position.y) / g.info.resolution)
    if 0 <= i < g.info.width and 0 <= j < g.info.height: return g.data[j * g.info.width + i]
    return None
print("costmap frame", cm.header.frame_id, "size", cm.info.width, cm.info.height, "res", cm.info.resolution)
hit = 0; n = 0; nn = {True:0, False:0}; hh = {True:0, False:0}
from nav_msgs.msg import Odometry
od = rospy.wait_for_message('/rto/odom', Odometry, timeout=10)
import tf2_ros
rx, ry = od.pose.pose.position.x, od.pose.pose.position.y
for (x, y) in peds:
    m = cell(mp, x, y)
    if m is None or m > 50: continue
    n += 1; best = 0
    for dx in [k * 0.05 for k in range(-6, 7)]:
        for dy in [k * 0.05 for k in range(-6, 7)]:
            if math.hypot(dx, dy) > 0.3: continue
            c = cell(cm, x + dx, y + dy); mm = cell(mp, x + dx, y + dy)
            if c is not None and mm is not None and mm < 50: best = max(best, c)
    d = math.hypot(x - rx, y - ry); near = d < 4.8
    nn[near] += 1
    if best >= 100: hh[near] += 1
print(f"peds in free map space: {n}; lethal(100) global-costmap cell within 0.3 m: within 4.8 m of robot {hh[True]}/{nn[True]}, farther {hh[False]}/{nn[False]}")
lethal_cm = sum(1 for c in cm.data if c >= 99); 
print("global costmap lethal cells:", lethal_cm)
