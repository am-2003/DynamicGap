#!/usr/bin/env python3
"""T019 (silverbolt): "blocked weave" moments of hg_iwr_r14 from the session bags (no sims).

  t019_blocked.py OUT_DIR SUITE=SESSION_DIR [SUITE=SESSION_DIR ...]

Per episode (only stages with <= 75 peds), at every 0.1 s of sim time from reset+0.3 s to episode end-0.02 s:
  blocked  = peds whose centre is within 0.7 m of the straight segment robot -> goal, counting only the first
             min(4 m, distance to goal) along it (0 <= projection <= that length)
  detour   = angle between the robot velocity (odom displacement over +-0.25 s, world frame) and the robot->goal direction
  speed    = |that velocity|;  closest = nearest ped centre distance
Moment = blocked >= 2 held >= 1.5 s (gaps of <= 0.2 s bridged), with speed > 0.25 m/s at every sample of it, detour >= 25 deg at
some sample of it, closest > 0.55 m from 1 s before its start to 3 s after its end, and the episode ends at the goal
(final odom within 1.1 m of the goal, the T016 rule). Score = max blocked x duration.
Writes OUT_DIR/{ts_<suite>.csv, episodes.csv, moments_all.csv}. Robot data /rto/odom, peds /pedsim_simulator/pedsim_agents_data.
"""
import ast
import bisect
import csv
import math
import os
import sys

sys.path.insert(0, "/root/arena_ws/src/planners/dynamic_gap/il_tools")
import il_bags  # noqa: E402

OUT = sys.argv[1]
SRC = [a.split("=", 1) for a in sys.argv[2:]]
DT, LOOK, HALF_W, N_BLOCK, MIN_LEN, BRIDGE = 0.1, 4.0, 0.7, 2, 1.5, 0.2
V_MOVE, DETOUR, CONTACT, PRE, POST, MAX_PEDS = 0.25, 25.0, 0.55, 1.0, 3.0, 75
os.makedirs(OUT, exist_ok=True)


def mean(x):
    return sum(x) / len(x) if x else float("nan")


ep_rows, moments = [], []
for suite, d in SRC:
    ev = il_bags.load_episode_events(d)
    sp = il_bags.episode_spans(ev)
    info = {int(e["episode"]): e for e in ev if e.get("event") == "reset"}
    anchors = sorted((float(e["sim_time"]), float(e["wall_time"])) for e in ev if e.get("sim_time") and e.get("wall_time"))
    odom, peds = [], []
    for topic, m, t in il_bags.read_messages(d, ["/rto/odom", "/pedsim_simulator/pedsim_agents_data"]):
        t = t.to_sec()
        if topic.endswith("odom"):
            p = m.pose.pose.position; odom.append((t, p.x, p.y))
        else:
            peds.append((t, [(a.pose.position.x, a.pose.position.y) for a in m.agent_states]))
    ot = [o[0] for o in odom]; pt = [p[0] for p in peds]

    def pos(t):
        return odom[max(0, min(len(odom) - 1, bisect.bisect_right(ot, t) - 1))]

    tsf = open(os.path.join(OUT, "ts_%s.csv" % suite), "w"); tw = csv.writer(tsf)
    tw.writerow(["episode", "stage", "t_s", "sim_time", "x", "y", "goal_dist", "blocked", "detour_deg", "speed", "closest", "n_peds"])
    for e, (a, b) in sorted(sp.items()):
        st = info[e]["stage"]
        if b is None:
            b = ot[-1]
        goal = ast.literal_eval(info[e]["goal"]); gx, gy = goal[0], goal[1]
        S = []; nped = 0
        t = a + 0.3
        while t < b - 0.02:
            j = bisect.bisect_right(pt, t) - 1
            if j < 0 or not peds[j][1]:
                t += DT; continue
            P = peds[j][1]; nped = max(nped, len(P))
            _, rx, ry = pos(t); p0, p1 = pos(t - 0.25), pos(t + 0.25)
            vx, vy = ((p1[1] - p0[1]) / (p1[0] - p0[0]), (p1[2] - p0[2]) / (p1[0] - p0[0])) if p1[0] > p0[0] else (0.0, 0.0)
            v = math.hypot(vx, vy)
            dx, dy = gx - rx, gy - ry; gd = math.hypot(dx, dy)
            ux, uy = (dx / gd, dy / gd) if gd > 1e-6 else (1.0, 0.0)
            L = min(LOOK, gd)
            blocked = 0; closest = 1e9
            for x, y in P:
                qx, qy = x - rx, y - ry
                closest = min(closest, math.hypot(qx, qy))
                s = qx * ux + qy * uy
                if 0.0 <= s <= L and abs(qx * uy - qy * ux) <= HALF_W:
                    blocked += 1
            det = math.degrees(math.acos(max(-1.0, min(1.0, (vx * ux + vy * uy) / v)))) if v > 1e-3 else float("nan")
            S.append((round(t - a, 2), t, rx, ry, gd, blocked, det, v, closest))
            tw.writerow([e, st, round(t - a, 2), round(t, 3), round(rx, 3), round(ry, 3), round(gd, 3), blocked,
                         "" if det != det else round(det, 1), round(v, 3), round(closest, 3), len(P)])
            t += DT
        if not S:
            continue
        O = [o for o in odom if a + 0.3 <= o[0] < b - 0.02]
        fgd = math.hypot(O[-1][1] - gx, O[-1][2] - gy)
        res = "GOAL" if fgd <= 1.1 else ("TIMEOUT" if (b - a) >= float(info[e]["timeout"]) - 0.6 else "OTHER")
        ep_rows.append(dict(suite=suite, episode=e, stage=st, peds=nped, result=res, duration_s=round(b - a, 1),
                            closest_min=round(min(s[8] for s in S), 3), max_blocked=max(s[5] for s in S),
                            s_blocked_ge2=round(DT * sum(s[5] >= N_BLOCK for s in S), 1), sim_t0=a))
        if nped > MAX_PEDS:
            continue
        # runs of blocked >= 2 (bridging gaps <= BRIDGE)
        runs, cur, gap0 = [], None, None
        for i, s in enumerate(S):
            if s[5] >= N_BLOCK:
                if cur is None:
                    cur = [i, i]
                cur[1] = i; gap0 = None
            elif cur is not None:
                gap0 = s[0] if gap0 is None else gap0
                if s[0] - gap0 >= BRIDGE:
                    runs.append(cur); cur, gap0 = None, None
        if cur:
            runs.append(cur)
        for i0, i1 in runs:
            W = S[i0:i1 + 1]
            t0, t1 = W[0][0], W[-1][0]
            dur = round(t1 - t0 + DT, 1)
            if dur < MIN_LEN:
                continue
            vmin = min(s[7] for s in W)
            dets = [s[6] for s in W if s[6] == s[6]]
            dmax = max(dets) if dets else 0.0
            ctx = [s[8] for s in S if t0 - PRE <= s[0] <= t1 + POST]
            cl = min(ctx)
            ok = dict(moving=vmin > V_MOVE, detour=dmax >= DETOUR, clear=cl > CONTACT, goal=res == "GOAL")
            moments.append(dict(suite=suite, episode=e, stage=st, peds=nped, t_start=t0, t_end=t1, duration_s=dur,
                                max_blocked=max(s[5] for s in W), mean_blocked=round(mean([s[5] for s in W]), 1),
                                max_detour_deg=round(dmax, 1), speed_min=round(vmin, 2), speed_mean=round(mean([s[7] for s in W]), 2),
                                closest_m=round(cl, 3), closest_in_window_m=round(min(s[8] for s in W), 3),
                                goal_dist_start=round(W[0][4], 1), episode_result=res,
                                passes=all(ok.values()), fails=",".join(k for k, v in ok.items() if not v),
                                score=round(max(s[5] for s in W) * dur, 2),
                                sim_start=round(W[0][1], 3), sim_end=round(W[-1][1], 3),
                                wall_start="", wall_end="", wall_pre2=""))
    tsf.close()
    # wall-clock (video) mapping, same interpolation as t018_post.sim_to_wall

    def sim_to_wall(ts):
        lo = max((x for x in anchors if x[0] <= ts), default=anchors[0])
        hi = min((x for x in anchors if x[0] > ts), default=None)
        if hi is None or hi[0] == lo[0]:
            prev = [x for x in anchors if x[0] < lo[0] - 1.0]
            slope = (lo[1] - prev[-1][1]) / (lo[0] - prev[-1][0]) if prev else 1.5
            return lo[1] + (ts - lo[0]) * slope
        return lo[1] + (ts - lo[0]) * (hi[1] - lo[1]) / (hi[0] - lo[0])
    for m in moments:
        if m["suite"] == suite and m["wall_start"] == "":
            m["wall_start"] = round(sim_to_wall(m["sim_start"]), 3)
            m["wall_end"] = round(sim_to_wall(m["sim_end"]), 3)
            m["wall_pre2"] = round(sim_to_wall(m["sim_start"] - 2.0), 3)
    print(suite, "episodes", sum(r["suite"] == suite for r in ep_rows), "runs", sum(m["suite"] == suite for m in moments),
          "passing", sum(m["suite"] == suite and m["passes"] for m in moments), flush=True)

moments.sort(key=lambda m: (not m["passes"], -m["score"]))
for name, rows in (("episodes.csv", ep_rows), ("moments_all.csv", moments)):
    with open(os.path.join(OUT, name), "w") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for m in moments[:25]:
    print(m["passes"], m["fails"], m["suite"], m["episode"], m["stage"], m["t_start"], m["t_end"], m["max_blocked"], m["max_detour_deg"],
          m["speed_min"], m["closest_m"], m["score"])
