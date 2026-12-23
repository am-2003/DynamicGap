# T038 (jazz): per-episode + per-contact scoring for the Ewan-replication runs.
# Contact/result logic is the T016 scorer (ops/silverbolt/t016/score_positions_v2_contacts.py) unchanged:
# contact = robot-to-ped centre <= 0.55 m, contacts separated by > 0.5 s, samples from reset+0.3 s to
# episode end-0.02 s, GOAL if final odom within 1.1 m of goal, TIMEOUT if duration >= timeout-0.6.
# Added (not used for counting): ped id / robot speed / ped speed at each contact, min distance.
# usage: python3 score_t038.py <run> <session_dir> <out_dir> [stage_substring ...]
#   appends to <out_dir>/episodes_<run>.csv and contacts_<run>.csv (one session per call)
import sys, os, math, csv, ast, bisect, re
sys.path.insert(0, "/root/arena_ws/src/planners/dynamic_gap/il_tools")
import il_bags
run, d, outd = sys.argv[1], sys.argv[2], sys.argv[3]; only = sys.argv[4:]
ev = il_bags.load_episode_events(d); sp = il_bags.episode_spans(ev)
info = {int(e["episode"]): e for e in ev if e.get("event") == "reset"}
er = [r for r in ev if r["event"] == "reset"]
odom, peds = [], []
for topic, m, t in il_bags.read_messages(d, ["/rto/odom", "/pedsim_simulator/pedsim_agents_data"]):
    t = t.to_sec()
    if topic.endswith("odom"):
        p = m.pose.pose.position; v = m.twist.twist.linear
        odom.append((t, p.x, p.y, math.hypot(v.x, v.y)))
    else:
        peds.append((t, [(a.pose.position.x, a.pose.position.y, a.id, math.hypot(a.twist.linear.x, a.twist.linear.y))
                         for a in m.agent_states]))
ot = [o[0] for o in odom]

def short(stage):
    m = re.search(r"(v\d+)$", stage); return m.group(1) if m else stage

rows, C = [], []
for e, (a, b) in sorted(sp.items()):
    st = info[e]["stage"]
    if only and not any(s in st for s in only): continue
    cut = b is None
    if cut: b = ot[-1]
    goal = ast.literal_eval(info[e]["goal"]); T = float(info[e]["timeout"]); D = []
    for t, P in peds:
        if a + 0.3 <= t < b - 0.02 and P:
            i = bisect.bisect_right(ot, t) - 1; o = odom[i]
            k = min(range(len(P)), key=lambda j: math.hypot(P[j][0] - o[1], P[j][1] - o[2]))
            D.append((t - a, math.hypot(P[k][0] - o[1], P[k][1] - o[2]), P[k][2], o[3], P[k][3]))
    runs = []; last = -9
    for t, c, pid, rv, pv in D:
        if c <= 0.55:
            if t - last > 0.5: runs.append(dict(t0=t, t1=t, min=c, ped=pid, rv0=rv, rv_min=rv, pv_min=pv, peds={pid}))
            else:
                r = runs[-1]; r["t1"] = t; r["peds"].add(pid)
                if c < r["min"]: r.update(min=c, ped=pid, rv_min=rv, pv_min=pv)
            last = t
    O = [o for o in odom if a + 0.3 <= o[0] < b - 0.02]; gd = math.hypot(O[-1][1] - goal[0], O[-1][2] - goal[1]); dur = b - a
    res = "GOAL" if gd <= 1.1 else "TIMEOUT" if dur >= T - .6 else ("CUT_OFF" if cut else "ABORTED")
    rows.append(dict(run=run, stage=short(st), episode=None, session=os.path.basename(d.rstrip("/")), session_episode=e,
                     scenario=info[e].get("scenario_file", ""), result=res, duration_s=round(dur, 1), goal_dist_m=round(gd, 2),
                     contacts=len(runs), contact_s=round(sum(r["t1"] - r["t0"] for r in runs), 2),
                     first_contact_s=round(runs[0]["t0"], 2) if runs else "",
                     speed_at_contact=round(runs[0]["rv0"], 2) if runs else "",
                     min_ped_m=round(min(x[1] for x in D), 3), reset_sim_time=round(a, 3), end_sim_time=round(b, 3)))
    for i, r in enumerate(runs):
        C.append(dict(run=run, stage=short(st), episode=None, session_episode=e, contact=i + 1, t=round(r["t0"], 2),
                      t_end=round(r["t1"], 2), length_s=round(r["t1"] - r["t0"], 2), sim_time=round(r["t0"] + a, 3),
                      ped_id=r["ped"], other_peds="|".join(sorted(p for p in r["peds"] if p != r["ped"])),
                      min_m=round(r["min"], 3), robot_speed_at_start=round(r["rv0"], 2),
                      robot_speed_at_min=round(r["rv_min"], 2), ped_speed_at_min=round(r["pv_min"], 2)))
# within-stage episode index (0..), in session order
cnt = {}
idx = {}
for r in rows:
    r["episode"] = cnt.get(r["stage"], 0); cnt[r["stage"]] = r["episode"] + 1; idx[r["session_episode"]] = r["episode"]
for c in C: c["episode"] = idx[c["session_episode"]]
os.makedirs(outd, exist_ok=True)
for name, L in (("episodes", rows), ("contacts", C)):
    if not L: continue
    p = os.path.join(outd, "%s_%s.csv" % (name, run)); new = not os.path.exists(p)
    with open(p, "a") as f:
        w = csv.DictWriter(f, fieldnames=list(L[0])); new and w.writeheader(); w.writerows(L)
for r in rows: print(*r.values())
