# DG contact analysis (Aditya 12/26): sort every DynamicGap contact in the final suite by cause, from the recorded bags.
# Contact = robot-ped centre <= 0.55 m (same as score_t038). For each contact, looking at the 3 s before it:
#   occluded   - the ped was hidden behind another ped (another ped within 0.45 m of the robot->ped line of sight) 1.0-2.5 s
#                before contact and only came into view < 1.0 s before it (Abdel's 4:38 case)
#   from_behind- the ped came from behind the robot (bearing > 110 deg off the robot's heading 1.5 s before)
#   pinned     - robot nearly stopped (mean speed < 0.12 m/s over the last 2 s) and >= 3 peds within 2 m: boxed in
#   head_on    - ped ahead (bearing < 45 deg) walking towards the robot (heading difference > 135 deg)
#   crossing   - ped ahead walking across the robot's path (heading difference 45-135 deg)
#   same_dir   - ped ahead walking the same way (heading difference < 45 deg): robot catches up / ped stops
#   dithering  - flagged in addition when the robot's turn rate changes sign >= 4 times in the last 3 s
#   other      - none of the above
# The first matching cause in that order is the contact's cause. usage (in il_aditya):
#   python3 contact_causes_1226.py <out_dir> <run_dir> [<run_dir> ...]   (run_dir = /root/il_data/<run>_<pc>_rec)
import sys, os, math, csv, ast, bisect, glob, collections
sys.path.insert(0, "/root/arena_ws/src/planners/dynamic_gap/il_tools")
import il_bags
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
EX = ('amended_1224_10_boxedin_bc4v3bc8_s3_ps', 'amended_1224_2_midcross_v6_s3_ps', 'amended_1224_10_boxedin_bc4v3bc8_m1_s3_ps')
ang = lambda a: (a + math.pi) % (2 * math.pi) - math.pi
def segd(p, a, b):
    ax, ay = b[0] - a[0], b[1] - a[1]; L = ax * ax + ay * ay
    t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / L))
    return math.hypot(p[0] - a[0] - t * ax, p[1] - a[1] - t * ay)
rows = []
for R in sys.argv[2:]:
    run = os.path.basename(R.rstrip('/'))
    for d in sorted(glob.glob(R + "/il_gap_selection/dgap_*")):
        ev = il_bags.load_episode_events(d); sp = il_bags.episode_spans(ev)
        info = {int(e["episode"]): e for e in ev if e.get("event") == "reset"}
        odom, peds = [], []
        for topic, m, t in il_bags.read_messages(d, ["/rto/odom", "/pedsim_simulator/pedsim_agents_data"]):
            t = t.to_sec()
            if topic.endswith("odom"):
                p = m.pose.pose.position; q = m.pose.pose.orientation; v = m.twist.twist
                yaw = math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))
                odom.append((t, p.x, p.y, yaw, math.hypot(v.linear.x, v.linear.y), v.angular.z))
            else:
                peds.append((t, {a.id: (a.pose.position.x, a.pose.position.y, a.twist.linear.x, a.twist.linear.y) for a in m.agent_states}))
        if not odom or not peds: continue
        ot = [o[0] for o in odom]; pt = [p[0] for p in peds]
        O = lambda t: odom[max(0, bisect.bisect_right(ot, t) - 1)]
        PS = lambda t: peds[max(0, bisect.bisect_right(pt, t) - 1)][1]
        for e, (a, b) in sorted(sp.items()):
            st = info[e]["stage"]
            if st in EX: continue
            if b is None: b = ot[-1]
            last = -9; cons = []
            for t, P in peds:
                if not (a + 0.3 <= t < b - 0.02) or not P: continue
                o = O(t); k = min(P, key=lambda j: math.hypot(P[j][0] - o[1], P[j][1] - o[2])); c = math.hypot(P[k][0] - o[1], P[k][1] - o[2])
                if c <= 0.55:
                    if t - last > 0.5: cons.append([t, k, c])
                    elif c < cons[-1][2]: cons[-1][1:] = [k, c]
                    last = t
            for t0, pid, cmin in cons:
                o0 = O(t0); P0 = PS(t0)
                tb = t0 - 1.5; ob = O(tb); Pb = PS(tb); pb = Pb.get(pid, P0[pid])
                bearing = abs(ang(math.atan2(pb[1] - ob[2], pb[0] - ob[1]) - ob[3]))
                pv = math.hypot(pb[2], pb[3]); hd = abs(ang(math.atan2(pb[3], pb[2]) - ob[3])) if pv > 0.05 else None
                sp2 = [o[4] for o in odom[bisect.bisect_left(ot, t0 - 2):bisect.bisect_right(ot, t0)]] or [o0[4]]
                crowd = sum(math.hypot(x[0] - o0[1], x[1] - o0[2]) < 2.0 for x in P0.values())
                def hidden(t):
                    o = O(t); P = PS(t)
                    if pid not in P: return False
                    tp = P[pid][:2]
                    return any(segd(x[:2], (o[1], o[2]), tp) < 0.45 and math.hypot(x[0] - o[1], x[1] - o[2]) < math.hypot(tp[0] - o[1], tp[1] - o[2]) for j, x in P.items() if j != pid)
                occl = any(hidden(t0 - s) for s in (1.0, 1.5, 2.0, 2.5)) and not any(hidden(t0 - s) for s in (0.2, 0.5, 0.8))
                wz = [o[5] for o in odom[bisect.bisect_left(ot, t0 - 3):bisect.bisect_right(ot, t0)] if abs(o[5]) > 0.15]
                flips = sum(1 for x, y in zip(wz, wz[1:]) if x * y < 0)
                if occl: cause = "occluded"
                elif bearing > math.radians(110): cause = "from_behind"
                elif sum(sp2) / len(sp2) < 0.12 and crowd >= 3: cause = "pinned"
                elif hd is not None and bearing < math.radians(45) and hd > math.radians(135): cause = "head_on"
                elif hd is not None and bearing < math.radians(70) and math.radians(45) <= hd <= math.radians(135): cause = "crossing"
                elif hd is not None and bearing < math.radians(70) and hd < math.radians(45): cause = "same_dir"
                else: cause = "other"
                rows.append(dict(run=run, session=os.path.basename(d), session_episode=e, stage=st, t=round(t0 - a, 2), ped=pid,
                                 min_m=round(cmin, 3), cause=cause, dithering=flips >= 4, turn_flips_3s=flips,
                                 bearing_deg=round(math.degrees(bearing)), ped_heading_vs_robot_deg=round(math.degrees(hd)) if hd is not None else "",
                                 robot_speed_2s=round(sum(sp2) / len(sp2), 2), peds_within_2m=crowd, goal_dist_m=round(math.dist((o0[1], o0[2]), ast.literal_eval(info[e]["goal"])[:2]), 1)))
        print(run, os.path.basename(d), "contacts so far", len(rows), flush=True)
with open(f"{OUT}/contact_causes.csv", "w") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
C = ["occluded", "from_behind", "pinned", "head_on", "crossing", "same_dir", "other"]
by = collections.defaultdict(collections.Counter)
for r in rows: by[r["stage"]][r["cause"]] += 1; by["ALL"][r["cause"]] += 1
L = ["# DynamicGap contact causes, final suite (" + ", ".join(os.path.basename(x.rstrip('/')) for x in sys.argv[2:]) + ")", "",
     "| stage | " + " | ".join(C) + " | total | dithering |", "|---" * (len(C) + 3) + "|"]
for s in [k for k in by if k != "ALL"] + ["ALL"]:
    n = sum(by[s].values()); dz = sum(r["dithering"] for r in rows if s == "ALL" or r["stage"] == s)
    L.append(f"| {s} | " + " | ".join(str(by[s][c]) for c in C) + f" | {n} | {dz} |")
L += ["", f"contacts near the goal (< 5 m): {sum(r['goal_dist_m'] < 5 for r in rows)} of {len(rows)}"]
open(f"{OUT}/contact_causes.md", "w").write("\n".join(L) + "\n"); print("\n".join(L))
