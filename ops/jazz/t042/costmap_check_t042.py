#!/usr/bin/env python3
# T042: same ped test as t041/costmap_ped_check.py (lethal cell within 0.3 m of a ped standing in free map space),
# for the GLOBAL costmap (must be 0 peds) and the LOCAL costmap (should still see nearby peds), plus a wall check:
# fraction of occupied /map cells that are lethal in the global costmap (must stay high).
import rospy, math
from nav_msgs.msg import OccupancyGrid, Odometry
from pedsim_msgs.msg import AgentStates
rospy.init_node("t042_costmap_check", anonymous=True)
gcm = rospy.wait_for_message("/rto/move_base_flex/global_costmap/costmap", OccupancyGrid, timeout=10)
lcm = rospy.wait_for_message("/rto/move_base_flex/local_costmap/costmap", OccupancyGrid, timeout=10)
mp = rospy.wait_for_message("/map", OccupancyGrid, timeout=10)
peds = [(a.pose.position.x, a.pose.position.y) for a in
        rospy.wait_for_message("/pedsim_simulator/simulated_agents", AgentStates, timeout=10).agent_states]
od = rospy.wait_for_message("/rto/odom", Odometry, timeout=10)
rx, ry = od.pose.pose.position.x, od.pose.pose.position.y

def cell(g, x, y):
    i = int((x - g.info.origin.position.x) / g.info.resolution); j = int((y - g.info.origin.position.y) / g.info.resolution)
    if 0 <= i < g.info.width and 0 <= j < g.info.height: return g.data[j * g.info.width + i]
    return None

def ped_hits(cm, label):
    nn = {True: 0, False: 0}; hh = {True: 0, False: 0}
    for (x, y) in peds:
        m = cell(mp, x, y)
        if m is None or m > 50: continue
        if cell(cm, x, y) is None: continue  # outside this costmap (local window)
        best = 0
        for dx in [k * 0.05 for k in range(-6, 7)]:
            for dy in [k * 0.05 for k in range(-6, 7)]:
                if math.hypot(dx, dy) > 0.3: continue
                c = cell(cm, x + dx, y + dy); mm = cell(mp, x + dx, y + dy)
                if c is not None and mm is not None and mm < 50: best = max(best, c)
        near = math.hypot(x - rx, y - ry) < 4.8
        nn[near] += 1
        if best >= 99: hh[near] += 1
    print(f"{label}: frame {cm.header.frame_id} {cm.info.width}x{cm.info.height}@{cm.info.resolution}; "
          f"peds on lethal cells: within 4.8 m {hh[True]}/{nn[True]}, farther {hh[False]}/{nn[False]}; "
          f"lethal cells total {sum(1 for c in cm.data if c >= 99)}")
    return hh[True] + hh[False]

g = ped_hits(gcm, "GLOBAL")
l = ped_hits(lcm, "LOCAL ")
occ = lethal = 0
for j in range(mp.info.height):
    for i in range(mp.info.width):
        if mp.data[j * mp.info.width + i] > 50:
            x = mp.info.origin.position.x + (i + .5) * mp.info.resolution; y = mp.info.origin.position.y + (j + .5) * mp.info.resolution
            c = cell(gcm, x, y)
            if c is None: continue
            occ += 1; lethal += c >= 99
print(f"WALLS: {lethal}/{occ} occupied /map cells lethal in global costmap ({100.0 * lethal / max(occ, 1):.1f}%)")
print("RESULT", "PASS" if g == 0 and occ and lethal / occ > 0.95 else "FAIL", f"(global ped hits {g}, local ped hits {l})")
