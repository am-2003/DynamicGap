# T018 (silverbolt): the T016 scorer (score_positions_v2_contacts.py) with the same rules and columns, plus:
#   max_local_crowd = most peds within 2.5 m of the robot centre at any sample, time_to_goal_s,
#   rtf per episode from reset(k) -> begin(k+1) in episodes.csv (also for the last episode),
#   and a per-sample timeseries (<out>_ts.csv: episode, t, peds within 2.5 m, robot speed, closest ped) for the moments.
# T016 rules: contact = robot-to-ped centre distance <= 0.55 m, contacts separated by > 0.5 s, samples from
# reset+0.3 s to episode end-0.02 s, GOAL if final odom within 1.1 m of goal, TIMEOUT if duration >= timeout-0.6.
# Robot speed = odom displacement over +-0.25 s / elapsed time (holonomic robot, so not the body-x twist).
# usage: python3 t018_score.py <session_dir> <out_csv> [stage_substring ...]
import sys, math, csv, ast, bisect
sys.path.insert(0, "/root/arena_ws/src/planners/dynamic_gap/il_tools")
import il_bags
d, out = sys.argv[1], sys.argv[2]; only = sys.argv[3:]
R_LOCAL = 2.5
ev = il_bags.load_episode_events(d); sp = il_bags.episode_spans(ev); info = {int(e["episode"]): e for e in ev if e.get("event") == "reset"}
er = [r for r in ev if r["event"] == "reset"]
begins = {int(r["episode"]): r for r in ev if r["event"] == "begin"}
odom, peds = [], []
for topic, m, t in il_bags.read_messages(d, ["/rto/odom", "/pedsim_simulator/pedsim_agents_data"]):
    t = t.to_sec()
    if topic.endswith("odom"): p = m.pose.pose.position; odom.append((t, p.x, p.y))
    else: peds.append((t, [(a.pose.position.x, a.pose.position.y) for a in m.agent_states]))
ot = [o[0] for o in odom]


def pos_at(t):
    i = max(0, min(len(odom) - 1, bisect.bisect_right(ot, t) - 1)); return odom[i]


def speed_at(t):
    a, b = pos_at(t - 0.25), pos_at(t + 0.25)
    return math.hypot(b[1] - a[1], b[2] - a[2]) / (b[0] - a[0]) if b[0] > a[0] else 0.0


rows = []; CL = []; TS = []
for e, (a, b) in sorted(sp.items()):
    st = info[e]["stage"]
    if only and not any(s in st for s in only): continue
    cut = b is None
    if cut: b = ot[-1]
    goal = ast.literal_eval(info[e]["goal"]); T = float(info[e]["timeout"]); D = []; nmax = 0; crowd = 0
    for t, P in peds:
        if a + 0.3 <= t < b - 0.02 and P:
            i = bisect.bisect_right(ot, t) - 1; o = odom[i]
            ds = [math.hypot(x - o[1], y - o[2]) for x, y in P]
            c = min(ds); n = sum(1 for x in ds if x <= R_LOCAL)
            D.append((t - a, c)); nmax = max(nmax, len(P)); crowd = max(crowd, n)
            TS.append((e, st, round(t - a, 2), round(t, 3), n, round(speed_at(t), 3), round(c, 3)))
    runs = []; last = -9
    for t, c in D:
        if c <= 0.55:
            if t - last > 0.5: runs.append([t, t, c, t + a])
            else: runs[-1][1] = t; runs[-1][2] = min(runs[-1][2], c)
            last = t
    O = [o for o in odom if a + 0.3 <= o[0] < b - 0.02]; gd = math.hypot(O[-1][1] - goal[0], O[-1][2] - goal[1]); dur = b - a
    res = "GOAL" if gd <= 1.1 else "TIMEOUT" if dur >= T - .6 else ("CUT_OFF" if cut else "ABORTED")
    k = [j for j, r in enumerate(er) if int(r["episode"]) == e][0]
    if e + 1 in begins:
        endr = begins[e + 1]
    elif k + 1 < len(er):
        endr = er[k + 1]
    else:
        endr = None
    if endr is not None:
        ws = float(endr["wall_time"]) - float(er[k]["wall_time"]); ss = float(endr["sim_time"]) - float(er[k]["sim_time"])
    else:
        ws = ss = float("nan")
    CL.append((e, st, runs))
    rows.append(dict(episode=e, stage=st, peds_in_sim=nmax, result=res, duration_s=round(dur, 1),
                     time_to_goal_s=round(dur, 1) if res == "GOAL" else "", goal_dist_m=round(gd, 2),
                     contacts=len(runs), contact_s=round(sum(r[1] - r[0] for r in runs), 2),
                     first_contact_s=round(runs[0][0], 1) if runs else "",
                     min_ped_m=round(min(c for _, c in D), 3), cf_success=res == "GOAL" and not runs,
                     max_local_crowd=crowd,
                     wall_s=round(ws, 1), sim_s=round(ss, 1), rtf=round(ss / ws, 2) if ws == ws and ws > 0 else ""))
C = [dict(session=d, episode=e_, stage=s_, contact=i + 1, t_in_episode_s=round(r[0], 2), sim_time_s=round(r[3], 2),
          length_s=round(r[1] - r[0], 2), min_m=round(r[2], 3)) for e_, s_, R in CL for i, r in enumerate(R)]
cw = csv.DictWriter(open(out.replace('.csv', '_contacts.csv'), 'w'),
                    fieldnames=['session', 'episode', 'stage', 'contact', 't_in_episode_s', 'sim_time_s', 'length_s', 'min_m'])
cw.writeheader(); cw.writerows(C)
tw = csv.writer(open(out.replace('.csv', '_ts.csv'), 'w'))
tw.writerow(['episode', 'stage', 't_in_episode_s', 'sim_time_s', 'peds_within_2_5m', 'robot_speed_mps', 'closest_ped_m'])
tw.writerows(TS)
w = csv.DictWriter(open(out, "w"), fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(*rows[0].keys())
for r in rows: print(*r.values())
