# T036 (silverbolt): extra analysis for Dean's v7 without groups, from the session bag(s).
# 1) per episode: side the robot passes the clusters = y where the robot path first crosses x = XC (14.4, C2 cluster's x
#    per the task); north if y > 12 else bottom. Also the robot's max/min y while 12 <= x <= 17 and its final position.
# 2) ped check for episode EP (default 0): speed per agent (median of |v| over samples with |v| > 0.05 between reset+3 s and
#    reset+30 s, plus 95th pct / max over the whole episode), and per cluster the lateral spread (max y - min y), the x spread
#    (max x - min x) and the max |y-offset deviation| from the spawn formation (offset to the cluster mean y) at t = 0, 5, 10, 15 s.
# usage: python3 t036_analysis.py <session_dir> <scenario_json> <out_dir> [EP]
import sys, os, math, csv, json, bisect, statistics as stt
sys.path.insert(0, "/root/arena_ws/src/planners/dynamic_gap/il_tools")
import il_bags
d, scen, outd = sys.argv[1:4]; EP = int(sys.argv[4]) if len(sys.argv) > 4 else 0
XC, YC = 14.4, 12.0
S = json.load(open(scen)); spec = {p["name"]: p for p in S["obstacles"]["dynamic"]}
groups = {}
for n, p in spec.items():
    if p.get("group"): groups.setdefault(p["group"], []).append(n)
ev = il_bags.load_episode_events(d); sp = il_bags.episode_spans(ev)
odom, peds = [], []
for topic, m, t in il_bags.read_messages(d, ["/rto/odom", "/pedsim_simulator/pedsim_agents_data"]):
    t = t.to_sec()
    if topic.endswith("odom"):
        p = m.pose.pose.position; odom.append((t, p.x, p.y))
    else:
        peds.append((t, {a.id: (a.pose.position.x, a.pose.position.y, math.hypot(a.twist.linear.x, a.twist.linear.y), a.forces.vmax)
                         for a in m.agent_states}))
os.makedirs(outd, exist_ok=True)
# 1) crossing side
rows = []
for e, (a, b) in sorted(sp.items()):
    if b is None: b = odom[-1][0]
    O = [o for o in odom if a + 0.3 <= o[0] < b - 0.02]
    cross = None
    for p, q in zip(O, O[1:]):
        if (p[1] - XC) * (q[1] - XC) <= 0 and p[1] != q[1]:
            f = (XC - p[1]) / (q[1] - p[1]); cross = (p[0] + f * (q[0] - p[0]) - a, p[2] + f * (q[2] - p[2])); break
    band = [o[2] for o in O if 12.0 <= o[1] <= 17.0]
    rows.append(dict(session_episode=e, cross_t=round(cross[0], 2) if cross else "", cross_y=round(cross[1], 2) if cross else "",
                     side=("north" if cross[1] > YC else "bottom") if cross else "no crossing",
                     max_x=round(max(o[1] for o in O), 2), y_min_x12to17=round(min(band), 2) if band else "",
                     y_max_x12to17=round(max(band), 2) if band else "", final_x=round(O[-1][1], 2), final_y=round(O[-1][2], 2)))
with open(os.path.join(outd, "t036_crossing_side.csv"), "w") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows: print(*r.values())
# 2) ped check, episode EP
a, b = sp[EP]; b = b if b is not None else peds[-1][0]
P = [(t - a, s) for t, s in peds if a <= t < b - 0.02]
spd = []
for n in sorted(spec, key=lambda s: int(s[5:])):
    v = [s[n][2] for t, s in P if n in s]; vm = [s[n][3] for t, s in P if n in s]
    steady = [s[n][2] for t, s in P if n in s and 3 <= t <= 30 and s[n][2] > 0.05]
    spd.append(dict(agent=n, group=spec[n].get("group", ""), json_vmax=spec[n].get("vmax", ""), msg_vmax=round(stt.median(vm), 3),
                    median_speed_3to30s=round(stt.median(steady), 3) if steady else "", p95_speed=round(sorted(v)[int(.95 * (len(v) - 1))], 3),
                    max_speed=round(max(v), 3)))
with open(os.path.join(outd, "t036_ped_speeds_ep%d.csv" % EP), "w") as f:
    w = csv.DictWriter(f, fieldnames=list(spd[0])); w.writeheader(); w.writerows(spd)
wall = [r for r in spd if r["group"].startswith("wall")]; oth = [r for r in spd if not r["group"].startswith("wall")]
print("wall agents: median speed 3-30 s: %.3f (range %.3f-%.3f), max %.3f, msg vmax %s" % (
    stt.median(r["median_speed_3to30s"] for r in wall), min(r["median_speed_3to30s"] for r in wall),
    max(r["median_speed_3to30s"] for r in wall), max(r["max_speed"] for r in wall), sorted({r["msg_vmax"] for r in wall})))
om = [r["median_speed_3to30s"] for r in oth if r["median_speed_3to30s"] != ""]
print("other agents: median speed 3-30 s: %.3f (range %.3f-%.3f), p95 max %.3f, max %.3f, msg vmax %s" % (
    stt.median(om), min(om), max(om), max(r["p95_speed"] for r in oth), max(r["max_speed"] for r in oth), sorted({r["msg_vmax"] for r in oth})))
form = []
for g, mem in sorted(groups.items()):
    off0 = {n: spec[n]["pos"][1] - stt.mean(spec[m]["pos"][1] for m in mem) for n in mem}
    for T in (0, 5, 10, 15):
        k = min(range(len(P)), key=lambda i: abs(P[i][0] - T)); t, s = P[k]
        if not all(n in s for n in mem): continue
        ys = {n: s[n][1] for n in mem}; xs = [s[n][0] for n in mem]; my = stt.mean(ys.values())
        form.append(dict(cluster=g, t=round(t, 2), y_spread=round(max(ys.values()) - min(ys.values()), 3),
                         spawn_y_spread=round(max(off0.values()) - min(off0.values()), 3), x_spread=round(max(xs) - min(xs), 3),
                         max_offset_dev=round(max(abs((ys[n] - my) - off0[n]) for n in mem), 3), mean_x=round(stt.mean(xs), 2), mean_y=round(my, 2)))
with open(os.path.join(outd, "t036_formation_ep%d.csv" % EP), "w") as f:
    w = csv.DictWriter(f, fieldnames=list(form[0])); w.writeheader(); w.writerows(form)
for r in form: print(*r.values())
