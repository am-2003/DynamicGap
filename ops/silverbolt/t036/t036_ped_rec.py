#!/usr/bin/env python3
# T036: log /pedsim_simulator/pedsim_agents_data at ~5 Hz (sim time) to CSV for the first-episode speed/formation check.
import rospy, sys, csv
from pedsim_msgs.msg import PedsimAgentsDataframe
out = sys.argv[1]; dur = float(sys.argv[2]) if len(sys.argv) > 2 else 200.0
f = open(out, 'w', newline=''); w = csv.writer(f); w.writerow(['t', 'id', 'x', 'y', 'vx', 'vy', 'vmax'])
last = [-1.0]; t0 = [None]
def cb(m):
    t = m.header.stamp.to_sec() or rospy.get_time()
    if t - last[0] < 0.2: return
    last[0] = t
    if t0[0] is None: t0[0] = t
    for a in m.agent_states:
        w.writerow([round(t, 3), a.id, round(a.pose.position.x, 3), round(a.pose.position.y, 3),
                    round(a.twist.linear.x, 3), round(a.twist.linear.y, 3), round(a.forces.vmax, 3)])
    f.flush()
    if t - t0[0] > dur: rospy.signal_shutdown('done')
rospy.init_node('t036_ped_rec', anonymous=True)
rospy.Subscriber('/pedsim_simulator/pedsim_agents_data', PedsimAgentsDataframe, cb, queue_size=1)
rospy.spin()
