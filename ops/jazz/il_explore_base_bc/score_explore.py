# T022 (jazz): T016 scorer (ops/silverbolt/t016/score_positions_v2_contacts.py) with the same contact rules
# (robot-ped centre distance <= 0.55 m, contacts > 0.5 s apart, samples reset+0.3 s .. end-0.02 s, GOAL if final odom
# within 1.1 m of goal, TIMEOUT if duration >= timeout-0.6), plus:
#  - max_local_crowd: most peds within 2.5 m of the robot in any sample; robot speed from /rto/odom twist
#  - rtf = sim s / wall s from this reset to the next 'begin' row of episodes.csv (so the last episode has one too)
#  - wall_start/wall_end (for video labels), and a per-sample timeline CSV (<out>_timeline.csv)
#  - moments CSV (<out>_moments.csv): stretches with >= 5 peds within 2.5 m, speed > 0.2 m/s and no contact sample,
#    gaps <= 0.5 s merged, kept if >= 1.0 s; plus one 'cf_goal_dense' row per collision-free goal with max local crowd >= 5.
# usage: python3 score_explore.py <session_dir> <out_csv> [video_start_wall.txt]
import sys, math, csv, ast, bisect, os
sys.path.insert(0, "/root/arena_ws/src/planners/dynamic_gap/il_tools")
import il_bags
d, out = sys.argv[1], sys.argv[2]
v0 = float(open(sys.argv[3]).read()) if len(sys.argv) > 3 and os.path.exists(sys.argv[3]) else None
ev = il_bags.load_episode_events(d); sp = il_bags.episode_spans(ev)
info = {int(e["episode"]): e for e in ev if e.get("event") == "reset"}
begin = {int(e["episode"]): e for e in ev if e.get("event") == "begin"}
odom, peds = [], []
for topic, m, t in il_bags.read_messages(d, ["/rto/odom", "/pedsim_simulator/pedsim_agents_data"]):
    t = t.to_sec()
    if topic.endswith("odom"):
        p = m.pose.pose.position; v = m.twist.twist.linear; odom.append((t, p.x, p.y, math.hypot(v.x, v.y)))
    else:
        peds.append((t, [(a.pose.position.x, a.pose.position.y) for a in m.agent_states]))
ot = [o[0] for o in odom]
rows, CL, TL, MO = [], [], [], []
def vid(e, s):  # video time of sim time s in episode e (linear sim->wall inside the episode)
    r = info[e]; b = begin.get(e + 1)
    if v0 is None or b is None: return ""
    ws, ss, we, se = float(r["wall_time"]), float(r["sim_time"]), float(b["wall_time"]), float(b["sim_time"])
    return round(ws + (s - ss) * (we - ws) / max(se - ss, 1e-6) - v0, 1)
for e, (a, b) in sorted(sp.items()):
    st = info[e]["stage"]; cut = b is None
    if cut: b = ot[-1]
    goal = ast.literal_eval(info[e]["goal"]); T = float(info[e]["timeout"]); D = []; nmax = 0; lmax = 0
    for t, P in peds:
        if a + 0.3 <= t < b - 0.02 and P:
            i = bisect.bisect_right(ot, t) - 1; o = odom[i]
            ds = [math.hypot(x - o[1], y - o[2]) for x, y in P]
            nl = sum(1 for x in ds if x <= 2.5)
            D.append((t - a, min(ds))); nmax = max(nmax, len(P)); lmax = max(lmax, nl)
            TL.append(dict(episode=e, stage=st, t_s=round(t - a, 2), sim_time_s=round(t, 2), peds_2p5m=nl,
                           speed_mps=round(o[3], 3), min_ped_m=round(min(ds), 3)))
    runs = []; last = -9
    for t, c in D:
        if c <= 0.55:
            if t - last > 0.5: runs.append([t, t, c, t + a])
            else: runs[-1][1] = t; runs[-1][2] = min(runs[-1][2], c)
            last = t
    O = [o for o in odom if a + 0.3 <= o[0] < b - 0.02]; gd = math.hypot(O[-1][1] - goal[0], O[-1][2] - goal[1]); dur = b - a
    res = "GOAL" if gd <= 1.1 else "TIMEOUT" if dur >= T - .6 else ("CUT_OFF" if cut else "ABORTED")
    r0, b1 = info[e], begin.get(e + 1)
    if b1: ws = float(b1["wall_time"]) - float(r0["wall_time"]); ss = float(b1["sim_time"]) - float(r0["sim_time"])
    else: ws = ss = float("nan")
    CL.append((e, st, runs))
    cf = res == "GOAL" and not runs
    rows.append(dict(episode=e, stage=st, peds_in_sim=nmax, result=res, duration_s=round(dur, 1), goal_dist_m=round(gd, 2),
        contacts=len(runs), contact_s=round(sum(r[1] - r[0] for r in runs), 2), first_contact_s=round(runs[0][0], 1) if runs else "",
        min_ped_m=round(min(c for _, c in D), 3), cf_success=cf, max_local_crowd=lmax,
        wall_s=round(ws, 1), sim_s=round(ss, 1), rtf=round(ss / ws, 2) if ws == ws and ws > 0 else "",
        wall_start=r0["wall_time"], wall_end=b1["wall_time"] if b1 else "nan"))
    # dense-crowd stretches that keep moving with no contact
    S = [x for x in TL if x["episode"] == e]
    good = [x for x in S if x["peds_2p5m"] >= 5 and x["speed_mps"] > 0.2 and x["min_ped_m"] > 0.55]
    seg = []
    for x in good:
        if seg and x["t_s"] - seg[-1][-1]["t_s"] <= 0.5: seg[-1].append(x)
        else: seg.append([x])
    for g in seg:
        t1, t2 = g[0]["t_s"], g[-1]["t_s"]
        if t2 - t1 < 1.0: continue
        W = [x for x in S if t1 <= x["t_s"] <= t2]
        if any(x["min_ped_m"] <= 0.55 for x in W): continue
        pk = max(x["peds_2p5m"] for x in g); mn = min(x["min_ped_m"] for x in W); sp_ = sum(x["speed_mps"] for x in g) / len(g)
        MO.append(dict(kind="dense_pass", episode=e, stage=st, t_start_s=t1, t_end_s=t2, length_s=round(t2 - t1, 1),
            peds_2p5m_max=pk, peds_2p5m_mean=round(sum(x["peds_2p5m"] for x in g) / len(g), 1), speed_mean_mps=round(sp_, 2),
            closest_ped_m=round(mn, 2), outcome=res, video_t_start=vid(e, t1 + a), video_t_end=vid(e, t2 + a),
            description="keeps %.2f m/s for %.1f s with up to %d peds within 2.5 m, closest %.2f m, no contact" % (sp_, t2 - t1, pk, mn)))
    if cf and lmax >= 5:
        MO.append(dict(kind="cf_goal_dense", episode=e, stage=st, t_start_s=0.3, t_end_s=round(dur, 1), length_s=round(dur, 1),
            peds_2p5m_max=lmax, peds_2p5m_mean="", speed_mean_mps=round(sum(o[3] for o in O) / len(O), 2),
            closest_ped_m=round(min(c for _, c in D), 2), outcome=res, video_t_start=vid(e, a), video_t_end=vid(e, b),
            description="collision-free goal in %.1f s with up to %d peds within 2.5 m, closest %.2f m" % (dur, lmax, min(c for _, c in D))))
C = [dict(session=d, episode=e_, stage=s_, contact=i + 1, t_in_episode_s=round(r[0], 2), sim_time_s=round(r[3], 2),
          length_s=round(r[1] - r[0], 2), min_m=round(r[2], 3)) for e_, s_, R in CL for i, r in enumerate(R)]
def wr(path, R, f):
    w = csv.DictWriter(open(path, "w"), fieldnames=f); w.writeheader(); w.writerows(R)
wr(out.replace('.csv', '_contacts.csv'), C, ['session', 'episode', 'stage', 'contact', 't_in_episode_s', 'sim_time_s', 'length_s', 'min_m'])
wr(out.replace('.csv', '_timeline.csv'), TL, ['episode', 'stage', 't_s', 'sim_time_s', 'peds_2p5m', 'speed_mps', 'min_ped_m'])
wr(out.replace('.csv', '_moments.csv'), MO, ['kind', 'episode', 'stage', 't_start_s', 't_end_s', 'length_s', 'peds_2p5m_max', 'peds_2p5m_mean',
   'speed_mean_mps', 'closest_ped_m', 'outcome', 'video_t_start', 'video_t_end', 'description'])
wr(out, rows, list(rows[0]))
print("session", d)
for r in rows: print(*r.values())
print(len(C), "contacts,", len(MO), "moments")
