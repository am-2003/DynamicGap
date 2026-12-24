"""T035: score the reproduction run (one row per episode) with t035_metrics; result logic as score_t038.py
(GOAL if final odom within 1.1 m of goal, TIMEOUT if duration >= timeout - 0.6, samples from reset + 0.3 s).
The benchmark lets each episode run to ~31 s; 'result' is judged at the 30 s timeout (goal distance at <= 30 s),
'result_t038' with the final odom as score_t038.py does.
usage (in il_aditya): python3 t035_score.py OUT.csv SESSION_DIR [SESSION_DIR ...]
"""
import ast
import csv
import math
import os
import sys

sys.path.insert(0, "/root/arena_ws/src/planners/dynamic_gap/il_tools")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import il_bags  # noqa: E402
from t035_metrics import metrics  # noqa: E402

out, dirs = sys.argv[1], sys.argv[2:]
rows = []
for d in dirs:
    ev = il_bags.load_episode_events(d)
    sp = il_bags.episode_spans(ev)
    info = {int(e["episode"]): e for e in ev if e.get("event") == "reset"}
    odom, peds = [], []
    for topic, m, t in il_bags.read_messages(d, ["/rto/odom", "/pedsim_simulator/pedsim_agents_data"]):
        t = t.to_sec()
        if topic.endswith("odom"):
            p = m.pose.pose.position
            odom.append((t, p.x, p.y))
        else:
            peds.append((t, [(a.pose.position.x, a.pose.position.y, a.twist.linear.x, a.twist.linear.y)
                             for a in m.agent_states]))
    k, prev = 0, None
    for e, (a, b) in sorted(sp.items()):
        st = info[e]["stage"]
        if st != prev:
            k, prev = 0, st
        cut = b is None
        if cut:
            b = odom[-1][0]
        goal = ast.literal_eval(info[e]["goal"])
        T = float(info[e]["timeout"])
        O = [(t - a, x, y) for t, x, y in odom if a + 0.3 <= t < b - 0.02]
        P = [(t - a, q) for t, q in peds if a + 0.3 <= t < b - 0.02]
        if not O or not P:
            continue
        gd = math.hypot(O[-1][1] - goal[0], O[-1][2] - goal[1])
        dur = b - a
        res = "GOAL" if gd <= 1.1 else "TIMEOUT" if dur >= T - .6 else ("CUT_OFF" if cut else "ABORTED")
        r = dict(stage=st, episode=k, session=os.path.basename(d.rstrip("/")), session_episode=e, result=None,
                 result_t038=res, duration_s=round(dur, 1), reset_sim_time=round(a, 3), end_sim_time=round(b, 3))
        r.update(metrics(O, P, goal, t_end=T))
        r["result"] = "GOAL" if r["goal_dist_end_m"] <= 1.1 else ("TIMEOUT" if res in ("GOAL", "TIMEOUT") else res)
        rows.append(r)
        k += 1
        print(" ".join("%s=%s" % kv for kv in r.items()))
with open(out, "w") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
