# T048: robot/ped positions at each contact (runs in il_aditya; reads session bags only).
# usage: python3 contact_pos_t048.py <out.csv> <rec_root> <contacts.csv> <episodes.csv> [stage ...]
import sys, os, csv, math, bisect, glob
sys.path.insert(0, "/root/arena_ws/src/planners/dynamic_gap/il_tools")
import il_bags
out, root, cfile, efile = sys.argv[1:5]; only = sys.argv[5:]
sess = {}
for r in csv.DictReader(open(efile)):
    sess[(r['stage'], r['session_episode'])] = r['session']
C = [r for r in csv.DictReader(open(cfile)) if not only or r['stage'] in only]
bysess = {}
for c in C:
    s = sess[(c['stage'], c['session_episode'])]
    bysess.setdefault(s, []).append(c)
new = not os.path.exists(out)
fh = open(out, 'a', newline=''); w = csv.writer(fh)
if new:
    w.writerow(['run', 'stage', 'session_episode', 'contact', 't', 'sim_time', 'ped_id', 'min_m', 'robot_x', 'robot_y',
                'robot_vx', 'robot_vy', 'ped_x', 'ped_y', 'ped_vx', 'ped_vy', 'robot0_x', 'robot0_y'])
for s, cs in bysess.items():
    d = glob.glob(os.path.join(root, 'il_gap_selection', s))[0]
    odom, peds = [], []
    for topic, m, t in il_bags.read_messages(d, ["/rto/odom", "/pedsim_simulator/pedsim_agents_data"]):
        t = t.to_sec()
        if topic.endswith('odom'):
            p = m.pose.pose.position; v = m.twist.twist.linear
            odom.append((t, p.x, p.y, v.x, v.y))
        else:
            peds.append((t, {a.id: (a.pose.position.x, a.pose.position.y, a.twist.linear.x, a.twist.linear.y) for a in m.agent_states}))
    ot = [o[0] for o in odom]; pt = [p[0] for p in peds]
    for c in cs:
        ts = float(c['sim_time']); t0 = ts - float(c['t'])
        o = odom[max(0, bisect.bisect_right(ot, ts) - 1)]
        o0 = odom[min(len(odom) - 1, bisect.bisect_left(ot, t0 + 0.3))]
        P = peds[max(0, bisect.bisect_right(pt, ts) - 1)][1]
        a = P.get(c['ped_id'], (float('nan'),) * 4)
        w.writerow([c['run'], c['stage'], c['session_episode'], c['contact'], c['t'], c['sim_time'], c['ped_id'], c['min_m'],
                    *(round(x, 3) for x in (o[1], o[2], o[3], o[4], a[0], a[1], a[2], a[3], o0[1], o0[2]))])
    fh.flush()
