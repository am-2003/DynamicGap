# T045 (jazz): approximate features for the 5 silverbolt no-dyn Ewan contacts (no bag on jazz).
# Robot: silverbolt track (ops/silverbolt/t029/tracks_nodyn_compact.npz: x, y, min ped dist at 10 Hz from reset+0.3 s).
# Peds: jazz_ff0 session, same stage, episode 0, at the same time since reset. Valid because under ff 0
# the peds ignore the robot and repeat to ~0.1-0.4 m between episodes on one PC, and silverbolt's RTF
# (0.59) matches jazz's (0.58); pedsim steps in wall time so ped positions per sim second depend on RTF.
# Check: distance between the named contact ped (jazz proxy) and the silverbolt robot at contact start.
# usage (container): python3 proxy_nobag_t045.py manifest_t045.csv tracks_nodyn_compact.npz out.csv
import sys, csv, math, collections
import numpy as np
sys.path.insert(0, "/root/arena_ws/src/planners/dynamic_gap/il_tools")
import il_bags, rosbag, rospy

man, npz, outp = sys.argv[1:4]
JS = "/root/il_data/ewan_replicate_1222/il_gap_selection/dgap_26-12-22_20-36-14_ewan_50ped_daniel_v2"
TR = np.load(npz)
ev = il_bags.load_episode_events(JS)
first = {}
for e in ev:
    if e["event"] == "reset" and e["stage"].endswith(tuple("_v%d" % i for i in range(2, 12))):
        st = e["stage"].split("_")[-1]
        first.setdefault(st, e)


def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def surrounded(rel, n_min):
    if len(rel) < n_min:
        return False
    ang = np.sort(np.arctan2(rel[:, 1], rel[:, 0]))
    gaps = np.diff(np.concatenate([ang, [ang[0] + 2 * math.pi]]))
    return math.degrees(gaps.max()) < 180


rows = []
bag = il_bags.bag_files(JS)[0]
for r in csv.DictReader(open(man)):
    if r["run"] != "silverbolt_ff0_nodyn":
        continue
    st, ep, t = r["stage"], int(r["episode"]), float(r["t"])
    a = TR["%s_ep%d" % (st, ep)]
    tr = np.column_stack([0.3 + 0.1 * np.arange(len(a)), a[:, 0], a[:, 1], a[:, 2]])
    e = first[st]; Tr = float(e["sim_time"]); start = eval(e["start"]); goal = eval(e["goal"])
    peds = []
    b = rosbag.Bag(bag)
    for _, m, tt in b.read_messages(topics=["/pedsim_simulator/pedsim_agents_data"],
                                     start_time=rospy.Time.from_sec(Tr + t - 3.5), end_time=rospy.Time.from_sec(Tr + t + 0.5)):
        peds.append((tt.to_sec() - Tr, {a.id: (a.pose.position.x, a.pose.position.y) for a in m.agent_states}))
    b.close()

    def P(ts):
        return min(peds, key=lambda f: abs(f[0] - ts))[1]

    def R(ts):
        return np.array([np.interp(ts, tr[:, 0], tr[:, 1]), np.interp(ts, tr[:, 0], tr[:, 2])])

    def rv(ts, dt):
        return (R(ts) - R(ts - dt)) / dt

    pid = r["ped_id"]
    o = R(t); v0 = rv(t, 0.5); vw = rv(t - 0.5, 2.0); rs = float(np.hypot(*v0))
    rhead = math.atan2(v0[1], v0[0]) if rs > 0.15 else math.atan2(vw[1], vw[0])
    pw = (np.array(P(t - 0.5)[pid]) - np.array(P(t - 2.5)[pid])) / 2.0
    p0 = np.array(P(t)[pid]); pv0 = (p0 - np.array(P(t - 1.0)[pid]))
    p15 = np.array(P(t - 1.5)[pid]); o15 = R(t - 1.5)
    mh = math.atan2(vw[1], vw[0])
    rel_b = wrap(math.atan2(*(p15 - o15)[::-1]) - mh)
    relw = math.degrees(wrap(math.atan2(pw[1], pw[0]) - mh))
    cb = wrap(math.atan2(*(p0 - o)[::-1]) - rhead)
    side = "front" if abs(cb) < math.radians(45) else "rear" if abs(cb) > math.radians(135) else ("left" if cb > 0 else "right")
    xy = np.array(list(P(t).values())); dd = np.hypot(*(xy - o).T)
    box3 = crowd3 = False
    for ts, Q in peds:
        if t - 3 <= ts <= t:
            q = np.array(list(Q.values())); di = np.hypot(*(q - R(ts)).T)
            box3 |= surrounded(q[di <= 1.5] - R(ts), 3); crowd3 |= surrounded(q[di <= 3] - R(ts), 8)
    sp = [float(np.hypot(*rv(ts, 0.3))) for ts in np.arange(t - 3, t + 0.01, 0.1)]
    v3 = rv(t - 2.0, 1.0); h3 = math.atan2(v3[1], v3[0]) if np.hypot(*v3) > 0.15 else rhead
    rows.append(dict(cid=r["cid"], silverbolt_min_ped_m_at_t=round(float(np.interp(t, tr[:, 0], tr[:, 3])), 2),
                     proxy_ped_to_robot_m=round(float(np.hypot(*(p0 - o))), 2),
                     robot_x=round(o[0], 2), robot_y=round(o[1], 2),
                     dist_from_start=round(math.hypot(o[0] - start[0], o[1] - start[1]), 2),
                     dist_to_goal=round(math.hypot(o[0] - goal[0], o[1] - goal[1]), 2),
                     robot_speed=round(rs, 2), robot_heading_deg=round(math.degrees(rhead)),
                     robot_speed_min3s=round(min(sp), 2), robot_speed_mean3s=round(float(np.mean(sp)), 2),
                     robot_turn3s_deg=round(math.degrees(wrap(rhead - h3))),
                     ped_speed=round(float(np.hypot(*pv0)), 2), ped_heading_deg=round(math.degrees(math.atan2(pv0[1], pv0[0]))),
                     rel_heading_window_deg=round(relw), ped_bearing_1p5s_deg=round(math.degrees(rel_b)), contact_side=side,
                     peds_1p5m=int((dd <= 1.5).sum()), peds_3m=int((dd <= 3).sum()),
                     boxed_in_3s=int(box3), crowd_3s=int(crowd3)))
    print(rows[-1])
with open(outp, "w") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
